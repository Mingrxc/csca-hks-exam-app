<template>
  <c-session-prompts route="pages/ai/index" />
  <c-auth-frame>
  <view class="ai-page app-shell">
    <view v-if="historyOpen" class="history-mask" @click="historyOpen = false"></view>
    <view v-show="historyOpen" class="history-drawer" :class="{ open: historyOpen }">
      <view class="history-head">
        <text class="history-title">{{ t('历史问答') }}</text>
        <t-button theme="default" variant="text" size="small" :disabled="sending" @click="clearCurrentSession">
          {{ t('新建') }}
        </t-button>
        <button class="icon-button" :aria-label="t('关闭历史问答')" @click="historyOpen = false">
          <t-icon name="close" size="30rpx" />
        </button>
      </view>
      <scroll-view class="history-list" scroll-y>
        <button
          v-for="session in sessions"
          :key="session.id"
          class="history-item"
          :class="{ active: session.id === currentSessionId }"
          :disabled="sending"
          @click="switchSession(session.id)"
        >
          <text class="history-item-title">{{ session.title === '新会话' ? t('新会话') : session.title }}</text>
          <view class="history-item-meta">
            <text>{{ t('{n} 条消息', { n: session.messages.length }) }}</text>
            <text>{{ formatTimeLabel(session.updatedAt) }}</text>
          </view>
        </button>
      </scroll-view>
    </view>

    <view class="chat-shell">
      <view class="chat-head">
        <button class="icon-button" :aria-label="t('历史问答')" @click="historyOpen = true">
          <t-icon name="menu" size="34rpx" />
        </button>
        <text class="chat-title">{{ t('学习 AI 助手') }}</text>
        <button class="icon-button" :aria-label="t('新建会话')" :disabled="sending" @click="clearCurrentSession">
          <t-icon name="edit-1" size="34rpx" />
        </button>
      </view>

      <scroll-view class="chat-list" scroll-y :scroll-into-view="lastMessageId">
        <view v-if="currentMessages.length === 0" class="empty-state">
          <view class="welcome-icon"><t-icon name="chat" size="52rpx" /></view>
          <text class="welcome-title">{{ t('一起把问题想明白') }}</text>
          <view class="suggestion-list">
            <button v-for="item in suggestions" :key="item.key" class="suggestion-chip" @click="useSuggestion(item)">
              <text class="suggestion-title">{{ t(item.title) }}</text>
              <t-icon name="arrow-right" size="28rpx" />
            </button>
          </view>
        </view>
        <view v-for="(message, index) in currentMessages" :id="'message-' + index" :key="currentSessionId + '-' + index" class="message-row" :class="message.role">
          <view class="message-avatar" :class="message.role">{{ message.role === 'assistant' ? 'AI' : t("我") }}</view>
          <view class="message-bubble">
            <view class="message-head">
              <text class="message-role">{{ message.role === 'assistant' ? t('AI 助手') : userStore.userInfo.nickname || t('我') }}</text>
              <text class="message-time">{{ formatTimeLabel(message.createdAt) }}</text>
            </view>
            <text class="message-content" selectable>{{ message.content }}</text>
          </view>
        </view>
        <view v-if="sending" class="message-row assistant">
          <view class="message-avatar assistant">AI</view>
          <view class="message-bubble"><text class="message-content typing">{{ t('正在整理思路…') }}</text></view>
        </view>
      </scroll-view>

      <view class="composer">
        <text v-if="sendError" class="send-error">{{ sendError }}</text>
        <text v-if="historyNotSaved" class="send-error">{{ t('聊天记录暂时无法保存，离开前请保留需要的内容。') }}</text>
        <view v-if="contextDraft" class="attachment-row">
          <view class="attachment-chip">
            <t-icon name="book" size="24rpx" />
            <text>{{ t('已带上题目上下文') }}</text>
            <button class="attachment-close" :disabled="sending" :aria-label="t('移除上下文')" @click="removeContext">
              <t-icon name="close" size="22rpx" />
            </button>
          </view>
        </view>
        <view class="composer-input-bar">
          <view class="composer-field">
            <textarea
              class="composer-textarea"
              :value="draft"
              :maxlength="1000"
              :disabled="sending"
              auto-height
              confirm-type="send"
              :show-confirm-bar="false"
              :cursor-spacing="20"
              :aria-label="t('输入题目或你的困惑')"
              :placeholder="t('输入题目或你的困惑')"
              placeholder-style="color: #857970"
              @input="onDraftInput"
              @confirm="onDraftConfirm"
            />
          </view>
          <button
            class="composer-send"
            :aria-label="t('发送消息')"
            :loading="sending"
            :disabled="!canSend || sending"
            @tap="send"
          >
            {{ sending ? t('发送中') : t('发送') }}
          </button>
        </view>
      </view>
    </view>
  </view>
  </c-auth-frame>
</template>

<script setup lang="ts">
import { errorText, t } from '@/i18n'
import { usePageI18n } from '@/i18n/page'
import { computed, ref, watch } from 'vue'
import { onShareAppMessage, onShow } from '@dcloudio/uni-app'
import { createAppShareMessage } from '@/constants/share'
import { aiApi } from '@/features/ai/api'
import { takeQuestionPrefill, type QuestionPrefill } from '@/features/ai/questionChat'
import { sessionGeneration } from '@/shared/auth/session'
import { useUserStore } from '@/stores/user'
import type { ExamType } from '@/types/exam'

usePageI18n('pages/ai/index')

interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
  createdAt: number
}

interface ChatSession {
  id: string
  title: string
  updatedAt: number
  messages: ChatMessage[]
  examType: ExamType
  context: string
}

const userStore = useUserStore()
const sessions = ref<ChatSession[]>([])
const currentSessionId = ref('')
const draft = ref('')
const contextDraft = ref('')
const sending = ref(false)
const historyOpen = ref(false)
const activeExamType = ref<ExamType>('CSCA')
const boundUserId = ref(0)
const sendError = ref('')
const historyNotSaved = ref(false)
const sessionKey = () => `ai_sessions_v2_${boundUserId.value}`
const currentSessionKey = () => `ai_current_session_v2_${boundUserId.value}`

const suggestions = [
  { key: 's1', title: '备考怎么安排' },
  { key: 's2', title: '这道题怎么想' },
  { key: 's3', title: '错题怎么复盘' },
] as const

const currentSession = computed(() => sessions.value.find((item) => item.id === currentSessionId.value) || null)
const currentMessages = computed(() => currentSession.value?.messages || [])
const lastMessageId = computed(() => (currentMessages.value.length ? `message-${currentMessages.value.length - 1}` : ''))
const canSend = computed(() => userStore.isLogin && boundUserId.value === userStore.userInfo.id
  && !!(draft.value.trim() || contextDraft.value.trim()))

function createSession(title = '新会话'): ChatSession {
  return {
    id: `${Date.now()}-${Math.random().toString(16).slice(2, 8)}`,
    title,
    updatedAt: Date.now(),
    messages: [],
    examType: activeExamType.value,
    context: '',
  }
}

function normalizeSession(raw: any): ChatSession | null {
  if (!raw || typeof raw !== 'object') return null
  const messages = Array.isArray(raw.messages)
    ? raw.messages
        .map((message: any) => ({
          role: message?.role,
          content: typeof message?.content === 'string' ? message.content.trim().slice(0, 12000) : '',
          createdAt: Number(message?.createdAt || Date.now()),
        }))
        .filter((message: ChatMessage) => !!message.content && ['user', 'assistant'].includes(message.role)).slice(-60)
    : []
  return {
    id: String(raw.id || `${Date.now()}`),
    title: String(raw.title || '新会话'),
    updatedAt: Number(raw.updatedAt || Date.now()),
    messages,
    examType: raw.examType === 'HKS' ? 'HKS' : 'CSCA',
    context: typeof raw.context === 'string' ? raw.context.slice(0, 12000) : '',
  }
}

function saveSessions() {
  if (!userStore.isLogin || boundUserId.value !== userStore.userInfo.id) return
  try {
    uni.setStorageSync(sessionKey(), sessions.value.slice(0, 20))
    uni.setStorageSync(currentSessionKey(), currentSessionId.value)
    historyNotSaved.value = false
  } catch { historyNotSaved.value = true }
}

function ensureCurrentSession() {
  if (!currentSessionId.value || !sessions.value.some((item) => item.id === currentSessionId.value)) {
    const session = createSession()
    sessions.value = [session, ...sessions.value]
    currentSessionId.value = session.id
    saveSessions()
  }
}

function loadSessions() {
  let stored: unknown, current = ''
  try {
    stored = uni.getStorageSync(sessionKey())
    current = String(uni.getStorageSync(currentSessionKey()) || '')
  } catch { historyNotSaved.value = true }
  const normalized = Array.isArray(stored) ? stored.map(normalizeSession).filter(Boolean) as ChatSession[] : []
  sessions.value = normalized.length ? normalized.sort((a, b) => b.updatedAt - a.updatedAt).slice(0, 20) : [createSession()]
  currentSessionId.value = sessions.value.some((item) => item.id === current) ? current : sessions.value[0].id
  activeExamType.value = currentSession.value?.examType || userStore.primaryExam
  contextDraft.value = currentSession.value?.context || ''
  saveSessions()
}

function updateCurrentSession(mutator: (session: ChatSession) => void) {
  const index = sessions.value.findIndex((item) => item.id === currentSessionId.value)
  if (index < 0) return
  const session = { ...sessions.value[index], messages: [...sessions.value[index].messages] }
  mutator(session)
  session.messages = session.messages.slice(-60)
  session.updatedAt = Date.now()
  sessions.value.splice(index, 1, session)
  sessions.value = [...sessions.value].sort((a, b) => b.updatedAt - a.updatedAt)
  saveSessions()
}

function switchSession(id: string) {
  if (sending.value) return
  currentSessionId.value = id
  draft.value = ''
  contextDraft.value = currentSession.value?.context || ''
  sendError.value = ''
  activeExamType.value = currentSession.value?.examType || userStore.primaryExam
  historyOpen.value = false
  saveSessions()
}

function clearCurrentSession() {
  if (sending.value) return
  sendError.value = ''
  activeExamType.value = userStore.primaryExam
  if (currentSession.value && currentMessages.value.length === 0) {
    draft.value = ''
    contextDraft.value = ''
    historyOpen.value = false
    updateCurrentSession(session => { session.context = ''; session.examType = activeExamType.value })
    return
  }
  const nextSession = createSession()
  sessions.value = [nextSession, ...sessions.value].slice(0, 20)
  currentSessionId.value = nextSession.id
  draft.value = ''
  contextDraft.value = ''
  historyOpen.value = false
  saveSessions()
}

function formatTimeLabel(timestamp: number) {
  const date = new Date(timestamp)
  return `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
}

function appendPrefill(payload: QuestionPrefill) {
  clearCurrentSession()
  activeExamType.value = payload.examType
  updateCurrentSession(session => { session.examType = payload.examType; session.context = payload.context })
  draft.value = payload.content
  contextDraft.value = payload.context
}

function removeContext() {
  if (sending.value) return
  contextDraft.value = ''
  updateCurrentSession(session => { session.context = '' })
}

function useSuggestion(item: (typeof suggestions)[number]) {
  if (item.key === 's1') {
    activeExamType.value = userStore.primaryExam
    draft.value = t('帮我安排一个循序渐进的备考计划，先问清楚我的目标和可用时间。')
    contextDraft.value = t('我希望把刷题、错题复习和模拟练习安排到每天。')
    return
  }
  if (item.key === 's2') {
    activeExamType.value = userStore.primaryExam
    draft.value = t('这道题我卡住了，请直接讲解思路和判断依据。')
    contextDraft.value = ''
    return
  }
  activeExamType.value = userStore.primaryExam
  draft.value = t('这道题我做错了，帮我整理一下错因和复盘方法。')
  contextDraft.value = ''
}

interface ComposerInputEvent {
  detail: { value: string }
}

function onDraftInput(event: ComposerInputEvent) {
  if (!sending.value) { draft.value = event.detail.value; sendError.value = '' }
}

function onDraftConfirm(event: ComposerInputEvent) {
  if (sending.value) return
  // 键盘确认事件携带最新文本，避免漏掉尚未同步的输入。
  draft.value = event.detail.value
  return send()
}

async function send() {
  const questionText = draft.value.trim()
  const contextText = contextDraft.value.trim()
  if (!canSend.value || sending.value) return

  ensureCurrentSession()
  const generation = sessionGeneration()
  const ownerId = boundUserId.value
  const sessionId = currentSessionId.value
  const previousMessages = [...currentMessages.value]
  const previousTitle = currentSession.value!.title
  const requestCurrent = () => generation === sessionGeneration() && userStore.isLogin
    && boundUserId.value === ownerId && currentSessionId.value === sessionId
  sendError.value = ''
  updateCurrentSession((session) => {
    session.messages.push({ role: 'user', content: questionText || t('请讲解这道题的思路和判断依据。'), createdAt: Date.now() })
    session.examType = activeExamType.value
    session.context = contextText
    if (session.title === '新会话') {
      session.title = questionText.slice(0, 14) || '新会话'
    }
  })

  sending.value = true
  try {
    const history = currentMessages.value.slice(-12).map((message) => ({
      role: message.role,
      content: message.content,
    }))
    const response = await aiApi.chat({
      messages: history,
      examType: activeExamType.value,
      context: contextText || undefined,
    })
    if (!requestCurrent()) return
    draft.value = ''
    updateCurrentSession((session) => {
      session.messages.push({ role: 'assistant', content: response.reply, createdAt: Date.now() })
    })
  } catch (reason: any) {
    if (!requestCurrent()) return
    let message = reason?.message || '这次回复没有成功送达，请稍后再试。'
    if (reason?.statusCode === 404) message = '当前服务器尚未启用 AI 问答。'
    if (reason?.statusCode === 429) message = '发送太频繁，请稍后再试。'
    sendError.value = errorText(message)
    updateCurrentSession((session) => {
      session.messages = previousMessages
      session.title = previousTitle
    })
  } finally {
    if (requestCurrent()) sending.value = false
  }
}

watch(() => userStore.isLogin ? userStore.userInfo.id : 0, ownerId => {
  boundUserId.value = ownerId
  sessions.value = []
  currentSessionId.value = ''
  draft.value = ''
  contextDraft.value = ''
  sending.value = false
  historyOpen.value = false
  sendError.value = ''
  historyNotSaved.value = false
  if (ownerId) {
    activeExamType.value = userStore.primaryExam
    // 旧设备级缓存无法确认归属，不并入任何登录账号。
    loadSessions()
  }
}, { immediate: true, flush: 'sync' })

onShow(async () => {
  await userStore.restoreSession()
  if (!userStore.isLogin || sending.value) return
  const prefill = takeQuestionPrefill(boundUserId.value)
  if (prefill) appendPrefill(prefill)
})
// #ifdef MP-WEIXIN
onShareAppMessage(createAppShareMessage)
// #endif
</script>

<style lang="scss" scoped>
.ai-page { height: calc(100vh - var(--window-top, 0px) - var(--window-bottom, 0px)); min-height: 0; padding: 0; overflow: hidden; }
.send-error { display: block; margin: 12rpx 0; color: var(--app-danger); font-size: 24rpx; line-height: 1.6; }
.chat-shell { height: 100%; display: flex; flex-direction: column; padding: 0 28rpx; }
.chat-head { display: flex; align-items: center; gap: 16rpx; padding: 18rpx 0; border-bottom: 1rpx solid var(--app-border); flex-shrink: 0; }
.chat-title { flex: 1; min-width: 0; color: var(--app-text); font-size: 30rpx; font-weight: 600; }
.icon-button { display: flex; align-items: center; justify-content: center; width: 64rpx; height: 64rpx; margin: 0; padding: 0; background: var(--app-surface); color: var(--app-primary); border: 1rpx solid var(--app-border); border-radius: var(--app-radius-md); flex: none; }
.chat-list { flex: 1; height: 0; min-height: 0; width: 100%; }
.empty-state { padding: 48rpx 8rpx 32rpx; }
.welcome-icon { display: flex; align-items: center; justify-content: center; width: 96rpx; height: 96rpx; margin-bottom: 24rpx; border-radius: 28rpx; color: var(--app-success); background: var(--app-secondary-soft); }
.welcome-title { display: block; color: var(--app-text); font-size: 38rpx; line-height: 1.4; font-weight: 600; }
.suggestion-list { display: flex; flex-direction: column; gap: 16rpx; margin-top: 24rpx; }
.suggestion-chip { display: flex; align-items: center; justify-content: space-between; gap: 16rpx; width: 100%; margin: 0; padding: 24rpx; border: 1rpx solid var(--app-border); border-radius: var(--app-radius-lg); background: var(--app-surface); color: var(--app-primary); text-align: left; line-height: 1.6; }
.suggestion-title { display: block; color: var(--app-text); font-size: 26rpx; font-weight: 500; }
.message-row { display: flex; align-items: flex-start; gap: 14rpx; margin: 24rpx 0; }
.message-row.user { flex-direction: row-reverse; }
.message-avatar { display: flex; align-items: center; justify-content: center; width: 56rpx; height: 56rpx; flex: none; border-radius: 16rpx; color: var(--app-primary); background: var(--app-primary-soft); font-size: 20rpx; font-weight: 600; }
.message-avatar.assistant { color: var(--app-success); background: var(--app-secondary-soft); }
.message-bubble { flex: 1; min-width: 0; padding: 22rpx; border: 1rpx solid var(--app-border); border-radius: var(--app-radius-lg); background: var(--app-surface); }
.message-row.user .message-bubble { background: var(--app-primary-soft); border-color: #e5c9b7; }
.message-head { display: flex; align-items: center; justify-content: space-between; gap: 12rpx; }
.message-role, .message-time { font-size: 20rpx; color: var(--app-text-mute); }
.message-content { display: block; margin-top: 10rpx; font-size: 28rpx; line-height: 1.75; color: var(--app-text); white-space: pre-wrap; overflow-wrap: anywhere; }
.typing { color: var(--app-text-weak); }
.composer { flex-shrink: 0; padding: 20rpx 0 calc(18rpx + env(safe-area-inset-bottom)); border-top: 1rpx solid var(--app-border); }
.composer-input-bar { display: flex; align-items: flex-end; gap: 16rpx; padding: 14rpx 18rpx; min-height: 96rpx; border: 1rpx solid var(--app-border); border-radius: var(--app-radius-lg); background: var(--app-surface); }
// 微信端用原生容器分配输入栏宽度，避免组件外层改变布局。
.composer-field { flex: 1; width: 0; min-width: 0; padding: 10rpx 0; }
.composer-textarea { display: block; width: 100%; min-height: 44rpx; max-height: 220rpx; padding: 0; color: var(--app-text); background: transparent; font-size: 26rpx; line-height: 44rpx; }
.composer-send { display: flex; align-items: center; justify-content: center; flex: 0 0 auto; min-width: 104rpx; height: 68rpx; margin: 0; padding: 0 20rpx; border: 0; border-radius: 16rpx; color: #fffaf3; background: var(--app-primary); font-size: 26rpx; font-weight: 500; line-height: 68rpx; white-space: nowrap; }
.composer-send[disabled] { color: var(--app-text-mute); background: var(--app-primary-soft); }
.attachment-row { margin-bottom: 12rpx; }
.attachment-chip { display: inline-flex; align-items: center; gap: 8rpx; padding: 8rpx 14rpx; border-radius: 999px; background: var(--app-secondary-soft); color: var(--app-success); font-size: 20rpx; }
.attachment-close { margin: 0; padding: 0; background: transparent; color: inherit; display: flex; }
.history-mask { position: fixed; top: var(--window-top, 0px); bottom: var(--window-bottom, 0px); left: 0; right: 0; z-index: 30; background: rgba(47, 41, 38, 0.3); }
.history-drawer { position: fixed; top: var(--window-top, 0px); bottom: var(--window-bottom, 0px); left: 0; z-index: 31; width: 82%; max-width: 640rpx; padding: 28rpx; background: var(--app-surface); box-shadow: var(--app-shadow-lg); transform: translateX(-110%); transition: transform 0.2s ease; display: flex; flex-direction: column; }
.history-drawer.open { transform: translateX(0); }
.history-head { display: flex; align-items: center; gap: 10rpx; flex-shrink: 0; }
.history-title { flex: 1; font-size: 30rpx; font-weight: 600; }
.history-list { flex: 1; height: 0; margin-top: 24rpx; }
.history-item { width: 100%; margin: 0 0 14rpx; padding: 20rpx; background: var(--app-surface-quiet); border: 1rpx solid transparent; border-radius: var(--app-radius-md); text-align: left; line-height: 1.6; }
.history-item.active { background: var(--app-primary-soft); border-color: #e5c9b7; }
.history-item-title { display: block; font-size: 26rpx; color: var(--app-text); }
.history-item-meta { display: flex; justify-content: space-between; gap: 12rpx; margin-top: 8rpx; color: var(--app-text-mute); font-size: 20rpx; }
</style>
