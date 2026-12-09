const assert = require('node:assert/strict')
const test = require('node:test')
const vue = require('vue')
const fs = require('node:fs')
const path = require('node:path')
const { createLoader } = require('./helpers/load-source.cjs')

function environment(options = {}) {
  const storage = options.storage || new Map()
  const user = vue.reactive({ isLogin: options.loggedIn !== false,
    userInfo: { id: 7, nickname: '同学', targetExam: 'CSCA' }, primaryExam: 'CSCA',
    selectedExams: ['CSCA'], restoreSession: async () => {} })
  let generation = 1
  const requests = [], hooks = []
  const load = createLoader({
    '@/i18n/page': { usePageI18n() {} },
    '@/constants/share': { createAppShareMessage() {} },
    '@dcloudio/uni-app': { onShow: callback => hooks.push(callback), onShareAppMessage() {} },
    '@/stores/user': { useUserStore: () => user },
    '@/shared/auth/session': { sessionGeneration: () => generation },
    '@/features/ai/questionChat': { takeQuestionPrefill: () => options.prefill || null },
    '@/features/ai/api': { aiApi: { chat: async payload => {
      requests.push(payload)
      return options.chat ? options.chat(payload) : { reply: '解题思路', model: 'qwen4-max', usage: {} }
    } } },
  }, { uni: {
    getStorageSync: key => storage.get(key),
    setStorageSync: (key, value) => { if (options.failStorage) throw new Error('full'); storage.set(key, JSON.parse(JSON.stringify(value))) },
  } })
  const page = load('pages/ai/index.vue').default.setup({}, { expose() {} })
  return { page, load, user, requests, storage, hooks,
    switchAccount(id) { generation++; user.isLogin = false; user.userInfo.id = id; user.isLogin = !!id } }
}

test('AI is registered as a tab with both icons, and guests never log in or send automatically', async () => {
  const config = require('../src/pages.json')
  const entry = config.tabBar.list.find(item => item.pagePath === 'pages/ai/index')
  assert.ok(entry)
  for (const name of [entry.iconPath, entry.selectedIconPath]) assert.ok(fs.existsSync(path.join(__dirname, '../src', name)))
  const env = environment({ loggedIn: false })
  for (const hook of env.hooks) await hook()
  env.page.draft.value = '问题'
  await env.page.send()
  assert.equal(env.page.canSend.value, false)
  assert.equal(env.page.sessions.value.length, 0)
  assert.equal(env.requests.length, 0)
})

test('chat history is account scoped and legacy device-wide history is not adopted', async () => {
  const storage = new Map([['ai_sessions', [{ id: 'legacy', messages: [{ role: 'user', content: '旧设备私密问答' }] }]]])
  const env = environment({ storage })
  assert.equal(env.page.currentMessages.value.length, 0)
  env.page.draft.value = '我的问题'
  await env.page.send()
  assert.equal(env.page.currentMessages.value.length, 2)
  assert.ok(storage.has('ai_sessions_v2_7'))
  env.switchAccount(8)
  assert.equal(env.page.currentMessages.value.length, 0)
  assert.equal(env.page.draft.value, '')
  env.switchAccount(7)
  assert.equal(env.page.currentMessages.value[0].content, '我的问题')
  assert.equal(env.page.currentMessages.value[1].content, '解题思路')
  assert.ok(storage.has('ai_sessions'))
})

test('failed replies preserve the draft without inserting fake assistant messages or duplicate retry history', async () => {
  let fail = true
  const env = environment({ chat: async () => { if (fail) throw new Error('AI 服务繁忙，请稍后重试'); return { reply: '真实回复' } } })
  env.page.draft.value = '问题文本'
  await env.page.send()
  assert.equal(env.page.draft.value, '问题文本')
  assert.equal(env.page.currentMessages.value.length, 0)
  assert.ok(env.page.sendError.value)
  fail = false
  await env.page.send()
  assert.equal(env.page.currentMessages.value.length, 2)
  assert.equal(env.requests[1].messages.length, 1)
  assert.equal(env.page.draft.value, '')
})

test('unavailable routes and gateway throttling explain why a message was not sent', async () => {
  for (const [status, message] of [
    [404, '当前服务器尚未启用 AI 问答。'],
    [429, '发送太频繁，请稍后再试。'],
  ]) {
    const env = environment({ chat: async () => {
      throw Object.assign(new Error(`请求失败 (${status})`), { statusCode: status })
    } })
    env.page.draft.value = '请帮我安排备考计划'
    await env.page.send()
    assert.equal(env.page.sendError.value, message)
    assert.equal(env.page.draft.value, '请帮我安排备考计划')
    assert.equal(env.page.currentMessages.value.length, 0)
  }
})

test('double sends are blocked and old-account replies cannot enter the new account', async () => {
  const resolvers = []
  const env = environment({ chat: () => new Promise(resolve => resolvers.push(resolve)) })
  env.page.draft.value = '账号七的问题'
  const old = env.page.send()
  await env.page.send()
  assert.equal(env.requests.length, 1)
  env.switchAccount(8)
  env.page.draft.value = '账号八的问题'
  const current = env.page.send()
  resolvers[0]({ reply: '账号七的回复' })
  await old
  assert.equal(env.page.sending.value, true)
  assert.equal(env.page.currentMessages.value.length, 1)
  resolvers[1]({ reply: '账号八的回复' })
  await current
  assert.equal(env.page.currentMessages.value[1].content, '账号八的回复')
  assert.equal(env.page.sending.value, false)
})

test('question material is prefilled without sending and remains available for follow-up until removed', async () => {
  const env = environment({ prefill: { content: '请讲解', context: '数学题目与选项', examType: 'CSCA' } })
  for (const hook of env.hooks) await hook()
  assert.equal(env.requests.length, 0)
  assert.equal(env.page.contextDraft.value, '数学题目与选项')
  await env.page.send()
  env.page.draft.value = '为什么？'
  await env.page.send()
  assert.equal(env.requests[0].context, '数学题目与选项')
  assert.equal(env.requests[1].context, '数学题目与选项')
  assert.equal(env.requests[0].messages.length, 1)
  env.page.removeContext()
  assert.equal(env.page.currentSession.value.context, '')
})

test('storage failures do not turn a valid reply into a failed chat', async () => {
  const env = environment({ failStorage: true })
  env.page.draft.value = '问题'
  await env.page.send()
  assert.equal(env.page.currentMessages.value[1].content, '解题思路')
  assert.equal(env.page.sendError.value, '')
  assert.equal(env.page.historyNotSaved.value, true)
})

test('AI transport follows interface language, keeps authentication and allows the backend time budget', async () => {
  let request
  const load = createLoader({ '@/api/client': { request: async value => { request = value } }, '@/i18n': { getLanguage: () => 'en' } })
  await load('features/ai/api').aiApi.chat({ messages: [{ role: 'user', content: 'Question' }] })
  assert.equal(request.data.language, 'en')
  assert.equal(request.method, 'POST')
  assert.equal(request.timeoutMs, 60000)
  assert.notEqual(request.requireAuth, false)
})

test('question prefill uses the AI tab and cannot cross account or login-session boundaries', async () => {
  const user = { userInfo: { id: 7 } }
  let generation = 1
  const navigation = []
  const load = createLoader({
    '@/stores/user': { useUserStore: () => user }, '@/shared/auth/session': { sessionGeneration: () => generation },
    '@/shared/auth/navigation': { requireLogin: async () => true }, '@/i18n/ui': { showToast() {} },
  }, { uni: { switchTab: options => navigation.push(options.url) } })
  const chat = load('features/ai/questionChat')
  const question = { id: 1, stem: '题干', examType: 'CSCA', options: [{ key: 'A', text: '选项' }], answer: 'A' }
  await chat.openQuestionChat(question)
  assert.equal(navigation[0], '/pages/ai/index')
  assert.equal(chat.takeQuestionPrefill(8), null)
  await chat.openQuestionChat(question)
  generation++
  assert.equal(chat.takeQuestionPrefill(7), null)
  await chat.openQuestionChat(question)
  assert.match(chat.takeQuestionPrefill(7).context, /题干/)
  assert.equal(chat.takeQuestionPrefill(7), null)
})
