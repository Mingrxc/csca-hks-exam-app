<template>
  <view v-if="visible && sessionPrompt" class="prompt-mask" @touchmove.stop.prevent>
    <view class="prompt-card" role="dialog" :aria-label="title">
      <text class="prompt-title">{{ title }}</text>
      <view v-if="sessionPrompt.kind === 'nickname'" class="nickname-form">
        <text class="prompt-note">{{ t('设置一个昵称，方便大家认识你。也可以稍后在“我的”页面补充。') }}</text>
        <input class="nickname-input" type="nickname" :value="nickname" :disabled="saving" maxlength="64"
          :placeholder="t('输入昵称，或选择微信昵称')" @input="editNickname" @blur="blurNickname"
          @nicknamereview="reviewNickname" />
        <text v-if="error" class="prompt-error">{{ error }}</text>
        <view class="prompt-actions">
          <button class="prompt-secondary" :disabled="saving" @tap="dismissSessionPrompt">{{ t('稍后设置') }}</button>
          <button class="prompt-primary" :disabled="saving || !nickname.trim() || !nicknameAllowed" :loading="saving" @tap="saveNickname">{{ t('保存昵称') }}</button>
        </view>
      </view>
      <view v-else>
        <scroll-view scroll-y class="announcement-body"><text user-select>{{ sessionPrompt.announcement?.body }}</text></scroll-view>
        <view class="prompt-actions">
          <button class="prompt-secondary" @tap="dismissSessionPrompt">{{ t('我已知晓') }}</button>
          <button class="prompt-primary" @tap="giveFeedback">{{ t('我要反馈') }}</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { t, errorText } from '@/i18n'
import { useUserStore } from '@/stores/user'
import { userApi } from '@/features/user/api'
import { sessionGeneration } from '@/shared/auth/session'
import { promptRoute, sessionPrompt, prepareSessionPrompt, dismissSessionPrompt, announcementRendered } from '@/features/user/sessionPrompts'

const props = defineProps<{ route: string }>()
const user = useUserStore()
const nickname = ref('')
const nicknameAllowed = ref(true)
const error = ref('')
const saving = ref(false)
const viewMounted = ref(false)
const visible = computed(() => user.isLogin && promptRoute.value === props.route
  && sessionPrompt.value?.ownerId === user.userInfo.id)
const title = computed(() => sessionPrompt.value?.kind === 'nickname' ? t('设置你的昵称') : sessionPrompt.value?.announcement?.title || '')

watch(() => [user.isLogin, user.userInfo.id, promptRoute.value], () => {
  if (promptRoute.value === props.route) prepareSessionPrompt()
}, { immediate: true })

// 公告可能先于组件加载完成，挂载状态也要触发展示确认。
onMounted(() => { viewMounted.value = true })
onBeforeUnmount(() => { viewMounted.value = false })
watch(() => [viewMounted.value, visible.value, sessionPrompt.value], async () => {
  if (!viewMounted.value || !visible.value) return
  nickname.value = ''
  nicknameAllowed.value = true
  error.value = ''
  const current = sessionPrompt.value
  await nextTick()
  if (viewMounted.value && visible.value && sessionPrompt.value === current) announcementRendered()
}, { flush: 'post' })

function editNickname(event: any) {
  nickname.value = String(event.detail?.value || '')
  nicknameAllowed.value = true
  error.value = ''
}
function blurNickname(event: any) { nickname.value = String(event.detail?.value ?? nickname.value) }
function reviewNickname(event: any) {
  nicknameAllowed.value = event.detail?.pass !== false
  error.value = nicknameAllowed.value ? '' : t('昵称未通过审核，请修改后重试')
}

async function saveNickname() {
  const name = nickname.value.trim()
  if (saving.value || !name || !nicknameAllowed.value || name.length > 64) return
  saving.value = true
  const generation = sessionGeneration()
  try {
    const profile = await userApi.updateProfile({ nickname: name })
    if (generation !== sessionGeneration()) return
    user.applyProfile(profile)
    await dismissSessionPrompt()
  } catch (reason: any) {
    if (generation === sessionGeneration()) error.value = errorText(reason?.message || '昵称保存失败，请重试')
  } finally { saving.value = false }
}

function giveFeedback() {
  const announcement = sessionPrompt.value?.announcement
  dismissSessionPrompt()
  const title = encodeURIComponent(announcement?.title || '')
  uni.navigateTo({ url: `/pages/feedback/index?announcementId=${announcement?.id || ''}&announcementTitle=${title}` })
}
</script>

<style scoped>
.prompt-mask { position: fixed; inset: 0; z-index: 10000; display: flex; align-items: center; justify-content: center; padding: 36rpx; background: rgba(39, 31, 26, .48); }
.prompt-card { width: 100%; max-width: 660rpx; padding: 36rpx; border-radius: 28rpx; color: var(--app-text); background: var(--app-surface); box-sizing: border-box; }
.prompt-title { display: block; font-size: 34rpx; font-weight: 600; line-height: 1.5; }
.prompt-note { display: block; margin: 22rpx 0; color: var(--app-text-weak); font-size: 26rpx; line-height: 1.7; }
.nickname-input { height: 90rpx; padding: 0 20rpx; border: 1rpx solid var(--app-border); border-radius: 16rpx; background: var(--app-surface-quiet); font-size: 28rpx; }
.prompt-error { display: block; margin-top: 16rpx; color: var(--app-danger); font-size: 24rpx; }
.announcement-body { height: 48vh; margin-top: 24rpx; font-size: 27rpx; line-height: 1.9; white-space: pre-wrap; overflow-wrap: anywhere; }
.prompt-actions { display: flex; gap: 20rpx; margin-top: 32rpx; }
.prompt-actions button { flex: 1; margin: 0; padding: 20rpx 12rpx; border: 0; border-radius: 18rpx; font-size: 27rpx; line-height: 1.5; }
.prompt-actions button::after { border: 0; }
.prompt-secondary { color: var(--app-primary); background: var(--app-primary-soft); }
.prompt-primary { color: var(--app-surface); background: var(--app-primary); }
.prompt-primary[disabled] { color: var(--app-text-mute); background: var(--app-primary-soft); }
</style>
