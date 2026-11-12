const assert = require('node:assert/strict')
const test = require('node:test')
const vue = require('vue')
const { createLoader } = require('./helpers/load-source.cjs')
const flush = async () => { await new Promise(setImmediate); await vue.nextTick() }

function environment(options = {}) {
  const storage = options.storage || new Map()
  const user = vue.reactive({ isLogin: options.loggedIn !== false,
    userInfo: { id: 7, nicknameSet: options.nicknameSet !== false },
    applyProfile(profile) { this.userInfo.nicknameSet = profile.nickname_set } })
  let generation = 1
  let route = 'pages/index/index'
  const calls = [], navigation = [], mounted = [], unmounted = []
  const announcement = { id: 31, title: '本次更新', body: '更新正文' }
  const api = { pendingAnnouncement: async () => { calls.push('pending'); return options.pending ? options.pending() : announcement },
    markAnnouncementDisplayed: async id => { calls.push(['displayed', id]); if (options.failDisplay) throw new Error('offline') } }
  const load = createLoader({
    vue: { ...vue, onMounted: callback => mounted.push(callback), onBeforeUnmount: callback => unmounted.push(callback) },
    '@/stores/user': { useUserStore: () => user },
    '@/shared/auth/session': { sessionGeneration: () => generation },
    '@/constants/share': { isTimelinePreview: () => false },
    '@/features/content/api': { contentApi: api },
    '@/features/user/api': { userApi: { updateProfile: async payload => { calls.push(payload); return { nickname_set: true } } } },
  }, { uni: { getStorageSync: key => storage.get(key), setStorageSync: (key, value) => storage.set(key, structuredClone(value)),
    navigateTo: options => navigation.push(options.url) }, getCurrentPages: () => [{ route }] })
  const prompts = load('features/user/sessionPrompts')
  prompts.activatePromptPage()
  return { prompts, load, user, calls, navigation, storage,
    createPage(pageRoute = 'pages/index/index', mount = true) {
      const page = load('components/SessionPrompts/index.vue').default.setup({ route: pageRoute }, { expose() {} })
      if (mount) mounted.splice(0).forEach(callback => callback())
      return page
    },
    mount() { mounted.splice(0).forEach(callback => callback()) },
    unmount() { unmounted.splice(0).forEach(callback => callback()) },
    switchAccount(id) { generation++; user.userInfo.id = id },
    setRoute(value) { route = value; prompts.activatePromptPage() } }
}

test('guests and the login form do not fetch or display account prompts', async () => {
  const env = environment({ loggedIn: false })
  await env.prompts.prepareSessionPrompt()
  assert.equal(env.calls.length, 0)
  assert.equal(env.prompts.sessionPrompt.value, null)
  env.user.isLogin = true
  env.setRoute('pages/login/index')
  await env.prompts.prepareSessionPrompt()
  assert.equal(env.calls.length, 0)
})

test('nickname can be deferred and the announcement follows without blocking use', async () => {
  const env = environment({ nicknameSet: false })
  await env.prompts.prepareSessionPrompt()
  assert.equal(env.prompts.sessionPrompt.value.kind, 'nickname')
  assert.equal(env.calls.length, 0)
  await env.prompts.dismissSessionPrompt()
  assert.equal(env.prompts.sessionPrompt.value.kind, 'announcement')
  await env.prompts.dismissSessionPrompt()
  await env.prompts.prepareSessionPrompt()
  assert.equal(env.prompts.sessionPrompt.value, null)
  assert.equal(env.calls.filter(call => call === 'pending').length, 1)
})

test('rendering records display before either button is clicked; feedback keeps its context', async () => {
  const env = environment()
  const page = env.createPage()
  await flush()
  assert.equal(page.visible.value, true)
  assert.equal(env.calls.filter(call => Array.isArray(call) && call[0] === 'displayed').length, 1)
  env.prompts.announcementRendered()
  assert.equal(env.calls.filter(call => Array.isArray(call) && call[0] === 'displayed').length, 1)
  page.giveFeedback()
  assert.match(env.navigation[0], /announcementId=31/)
  assert.match(decodeURIComponent(env.navigation[0]), /announcementTitle=本次更新/)
  assert.equal(env.prompts.sessionPrompt.value, null)
})

test('a nickname save updates the account and advances to its announcement', async () => {
  const env = environment({ nicknameSet: false })
  const page = env.createPage()
  page.nickname.value = ' 新昵称 '
  await page.saveNickname()
  assert.equal(env.user.userInfo.nicknameSet, true)
  assert.equal(env.calls.find(call => call.nickname)?.nickname, '新昵称')
  assert.equal(env.prompts.sessionPrompt.value.kind, 'announcement')
})

test('a cached hidden page cannot acknowledge an announcement fetched after navigation', async () => {
  let resolve
  const env = environment({ pending: () => new Promise(done => { resolve = done }) })
  const page = env.createPage()
  env.setRoute('pages/exam/index')
  resolve({ id: 31, title: '更新', body: '正文' })
  await vue.nextTick(); await vue.nextTick()
  assert.equal(page.visible.value, false)
  assert.equal(env.calls.filter(Array.isArray).length, 0)
})

test('offline acknowledgements persist and are retried after reopening without redisplay', async () => {
  const first = environment({ failDisplay: true })
  await first.prompts.prepareSessionPrompt()
  first.prompts.announcementRendered()
  await vue.nextTick()
  const reopened = environment({ storage: first.storage })
  await reopened.prompts.prepareSessionPrompt()
  assert.equal(reopened.prompts.sessionPrompt.value, null)
  assert.equal(reopened.calls.filter(call => Array.isArray(call) && call[0] === 'displayed').length, 1)
  assert.equal(reopened.storage.get('announcement_displays_v1_7').pending.length, 0)
  reopened.switchAccount(8)
  await reopened.prompts.prepareSessionPrompt()
  assert.equal(reopened.prompts.sessionPrompt.value.ownerId, 8)
  assert.equal(reopened.prompts.sessionPrompt.value.announcement.id, 31)
})

test('a pending response cannot show an announcement after logout', async () => {
  let resolve
  const env = environment({ pending: () => new Promise(done => { resolve = done }) })
  const pending = env.prompts.prepareSessionPrompt()
  env.user.isLogin = false
  resolve({ id: 31 })
  await pending
  assert.equal(env.prompts.sessionPrompt.value, null)
})

test('backgrounding a displayed announcement does not open it again on return', async () => {
  const env = environment()
  await env.prompts.prepareSessionPrompt()
  env.prompts.announcementRendered()
  env.prompts.deactivatePromptPage()
  env.prompts.activatePromptPage()
  await env.prompts.prepareSessionPrompt()
  assert.equal(env.prompts.sessionPrompt.value, null)
  assert.equal(env.calls.filter(call => call === 'pending').length, 1)
})

test('an announcement loaded before page mounting is acknowledged once after rendering', async () => {
  const env = environment()
  await env.prompts.prepareSessionPrompt()
  const page = env.createPage('pages/index/index', false)
  await flush()
  assert.equal(page.visible.value, true)
  assert.equal(env.calls.filter(Array.isArray).length, 0)
  env.mount()
  await flush()
  assert.equal(env.calls.filter(Array.isArray).length, 1)
  env.prompts.deactivatePromptPage()
  const reopened = environment({ storage: env.storage })
  await reopened.prompts.prepareSessionPrompt()
  assert.equal(reopened.prompts.sessionPrompt.value, null)
})

test('a preloaded announcement on a hidden page waits until that page becomes visible', async () => {
  const env = environment()
  await env.prompts.prepareSessionPrompt()
  env.setRoute('pages/exam/index')
  env.createPage()
  await flush()
  assert.equal(env.calls.filter(Array.isArray).length, 0)
  env.setRoute('pages/index/index')
  await flush()
  assert.equal(env.calls.filter(Array.isArray).length, 1)
})

test('unmounting before the first render completes cannot acknowledge a display', async () => {
  const env = environment()
  await env.prompts.prepareSessionPrompt()
  env.createPage('pages/index/index', false)
  env.mount()
  env.unmount()
  await flush()
  assert.equal(env.calls.filter(Array.isArray).length, 0)
})
