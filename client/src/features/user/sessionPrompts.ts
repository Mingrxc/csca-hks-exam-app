import { ref } from 'vue'
import { useUserStore } from '@/stores/user'
import { contentApi } from '@/features/content/api'
import { sessionGeneration } from '@/shared/auth/session'
import { isTimelinePreview } from '@/constants/share'
import type { ApiContentItem } from '@/api/contracts'

export const promptRoute = ref('')
export const sessionPrompt = ref<{ ownerId: number; kind: 'nickname' | 'announcement'; announcement?: ApiContentItem } | null>(null)
const deferredNicknames = new Set<string>()
const checkedAnnouncements = new Set<string>()
let checking = ''
let promptSession = ''

const sessionKey = () => `${sessionGeneration()}:${useUserStore().userInfo.id}`
const displayKey = (ownerId: number) => `announcement_displays_v1_${ownerId}`
interface DisplayCache { displayed: number[]; pending: number[] }
const displayedInMemory = new Map<number, DisplayCache>()

function displayCache(ownerId: number): DisplayCache {
  if (displayedInMemory.has(ownerId)) return displayedInMemory.get(ownerId)!
  let saved: unknown
  try { saved = uni.getStorageSync(displayKey(ownerId)) } catch {}
  const validIds = (value: unknown): number[] => Array.isArray(value) ? value.filter(id => Number.isInteger(id) && id > 0) : []
  const value = saved as Partial<DisplayCache> | undefined
  const cache = { displayed: validIds(value?.displayed), pending: validIds(value?.pending) }
  displayedInMemory.set(ownerId, cache)
  return cache
}

function persistDisplayCache(ownerId: number) {
  try { uni.setStorageSync(displayKey(ownerId), displayCache(ownerId)) } catch {}
}

async function confirmDisplay(ownerId: number, id: number) {
  try { await contentApi.markAnnouncementDisplayed(id) } catch (reason: any) {
    if (reason?.statusCode !== 404) throw reason
  }
  const cache = displayCache(ownerId)
  cache.pending = cache.pending.filter(value => value !== id)
  persistDisplayCache(ownerId)
}

export function activatePromptPage() {
  const pages = getCurrentPages()
  promptRoute.value = pages[pages.length - 1]?.route || ''
}

export function deactivatePromptPage() {
  const current = sessionPrompt.value
  if (current?.kind === 'announcement' && displayCache(current.ownerId).displayed.includes(current.announcement!.id)) {
    sessionPrompt.value = null
  }
  promptRoute.value = ''
}

export async function prepareSessionPrompt() {
  const user = useUserStore()
  if (!user.isLogin) { sessionPrompt.value = null; promptSession = ''; return }
  if (!promptRoute.value || promptRoute.value === 'pages/login/index' || isTimelinePreview()) return
  const key = sessionKey()
  const ownerId = user.userInfo.id
  if (promptSession !== key) { sessionPrompt.value = null; promptSession = key }
  if (sessionPrompt.value?.ownerId === ownerId) return
  sessionPrompt.value = null
  if (!user.userInfo.nicknameSet && !deferredNicknames.has(key)) {
    sessionPrompt.value = { ownerId, kind: 'nickname' }
    return
  }
  if (checkedAnnouncements.has(key) || checking === key) return
  checking = key
  try {
    // 断网时先在当前设备去重，恢复连接后补记服务端，跨设备沿用账号记录。
    for (const id of [...displayCache(ownerId).pending]) {
      if (key !== sessionKey() || !user.isLogin) return
      try { await confirmDisplay(ownerId, id) } catch {}
    }
    if (key !== sessionKey() || !user.isLogin) return
    const announcement = await contentApi.pendingAnnouncement()
    if (key !== sessionKey() || !user.isLogin) return
    checkedAnnouncements.add(key)
    if (announcement && !displayCache(ownerId).displayed.includes(announcement.id)) {
      sessionPrompt.value = { ownerId, kind: 'announcement', announcement }
    }
  } catch {
    // 公告加载失败不阻塞使用，下次显示页面时重试。
  } finally { if (checking === key) checking = '' }
}

export function dismissSessionPrompt() {
  if (sessionPrompt.value?.kind === 'nickname') deferredNicknames.add(sessionKey())
  sessionPrompt.value = null
  return prepareSessionPrompt()
}

export function announcementRendered() {
  const user = useUserStore()
  const current = sessionPrompt.value
  if (!user.isLogin || current?.ownerId !== user.userInfo.id || current.kind !== 'announcement') return
  const id = current.announcement!.id
  const cache = displayCache(current.ownerId)
  if (cache.displayed.includes(id)) return
  cache.displayed.push(id)
  cache.pending.push(id)
  persistDisplayCache(current.ownerId)
  confirmDisplay(current.ownerId, id).catch(() => {})
}
