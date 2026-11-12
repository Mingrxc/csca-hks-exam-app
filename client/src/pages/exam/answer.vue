<template>
  <c-session-prompts route="pages/exam/answer" />
  <c-auth-frame>
  <view class="page app-page">
    <view class="top-bar app-card">
      <t-button class="top-action" theme="default" variant="text" size="small" shape="round" @click="confirmExit">
        {{ t("退出") }}
      </t-button>
      <view class="progress-info">
        <text class="question-index">{{ currentIndex + 1 }} / {{ questions.length }}</text>
      </view>
      <c-countdown-bar v-if="mode === 'exam'" :seconds="remainingSeconds" @timeout="submitExam(true)" />
      <t-tag class="mode-badge" :theme="mode === 'exam' ? 'danger' : 'success'" variant="light" shape="round">
        {{ mode === 'exam' ? t("考试模式") : t("练习模式") }}
      </t-tag>
    </view>

    <view class="progress-bar">
      <view class="progress-fill" :style="{ width: progressPercent + '%' }"></view>
    </view>

    <view class="question-area">
      <view class="question-card app-card app-card-pad" :id="'q-' + currentIndex">
        <view v-if="currentQuestion?.examType === 'CSCA'" class="question-language">
          <t-button theme="default" variant="outline" size="small" shape="round" @click="toggleQuestionLanguage">
            {{ examStore.questionLanguage === 'English' ? '中文' : 'English' }}
          </t-button>
        </view>
        <text v-if="missingEnglish" class="language-hint">{{ t('本题暂无英文版，已显示中文') }}</text>
        <c-question-item
          v-if="currentQuestion"
          :question="displayedQuestion"
          :index="currentIndex"
          :user-answer="answers[currentIndex] || ''"
          :show-result="!!showResult[currentIndex]"
          :is-favorite="currentQuestion?.isFavorite"
          :submitting="isSubmitting"
          @select="selectOption"
          @draft="setDraft"
          @submit="selectOption"
          @self-review="submitSelfReview"
          @favorite="toggleFavorite"
        />
        <view v-else class="empty-question">{{ t("试卷题目加载失败，请返回重新组卷。") }}</view>

        <view class="wrong-reason" v-if="showResult[currentIndex] && currentWrong">
          <text class="reason-label">{{ t("这道题为什么错了？") }}</text>
          <view class="reason-tags">
            <view
              class="reason-tag"
              :class="{ selected: currentSelectedReason === r }"
              v-for="r in wrongReasons"
              :key="r"
              @click="selectWrongReason(r)"
            >
              {{ t(r) }}
            </view>
          </view>
        </view>
      </view>
    </view>

    <view class="answer-sheet-mask" v-if="showSheet" @click="showSheet = false">
      <view class="answer-sheet" @click.stop>
        <c-answer-card
          :items="answerSheetItems"
          :total="questions.length"
          :answered-count="answeredCount"
          :current="currentIndex"
          @jump="jumpToAndClose"
        />
        <t-button class="sheet-close" block theme="default" variant="outline" shape="round" @click="showSheet = false">
          {{ t("关闭") }}
        </t-button>
      </view>
    </view>

    <view class="bottom-bar app-card">
      <t-button class="bar-btn" theme="default" variant="outline" shape="round" @click="showSheet = true">
        {{ t("答题卡") }}
      </t-button>
      <t-button class="bar-btn" theme="default" variant="outline" shape="round" :disabled="currentIndex === 0" @click="prevQuestion">
        {{ t("上一题") }}
      </t-button>
      <t-button
        v-if="currentIndex < questions.length - 1"
        class="bar-btn"
        theme="primary"
        shape="round"
        @click="nextQuestion"
      >
        {{ t("下一题") }}
      </t-button>
      <t-button v-else class="bar-btn" theme="primary" shape="round" @click="submitExam()">{{ t("交卷") }}</t-button>
    </view>
  </view>
  </c-auth-frame>
</template>

<script setup lang="ts">
import { showToast } from '@/i18n/ui'
import { t } from '@/i18n'
import { usePageI18n } from '@/i18n/page'
import { ref, onMounted, watch, nextTick } from 'vue'
import { onShareAppMessage } from '@dcloudio/uni-app'
import { createAppShareMessage } from '@/constants/share'
import { confirmAction } from '@/shared/ui/confirm'
import { useAnswerSession } from '@/features/exam/useAnswerSession'
import { useUserStore } from '@/stores/user'

usePageI18n('pages/exam/answer')

const {
  examStore, mode, currentIndex, answers, showResult, questions, remainingSeconds,
  currentQuestion, displayedQuestion, missingEnglish, toggleQuestionLanguage, progressPercent, answeredCount, currentCorrect, currentWrong, currentSelectedReason,
  answerSheetItems, wrongReasons, toggleFavorite, selectOption, selectWrongReason,
  commitElapsedTime, moveTo, setDraft, submitSelfReview, isSubmitting,
} = useAnswerSession()
const showSheet = ref(false)

watch(currentIndex, async () => {
  await nextTick()
  const pages = getCurrentPages()
  if (pages[pages.length - 1]?.route === 'pages/exam/answer') {
    uni.pageScrollTo({ scrollTop: 0, duration: 0 })
  }
})

const prevQuestion = () => moveTo(currentIndex.value - 1)
const nextQuestion = () => moveTo(currentIndex.value + 1)
const jumpTo = (i: number) => moveTo(i)
const jumpToAndClose = (i: number) => {
  jumpTo(i)
  showSheet.value = false
}

const confirmExit = async () => {
  if (isSubmitting.value) {
    showToast({ title: '正在保存答案，请稍候', icon: 'none' })
    return
  }
  examStore.persistProgress()
  const confirmed = await confirmAction({
    title: '暂时退出',
    content: '当前答题进度已保存在本机，下次进入答题页可继续。',
    confirmText: '退出',
  })
  if (confirmed) uni.navigateBack()
}

const completeExam = () => {
  if (!examStore.paperId) {
    showToast({ title: '试卷信息已失效，请重新组卷', icon: 'none' })
    uni.navigateBack()
    return
  }
  commitElapsedTime()
  examStore.finish()
  uni.redirectTo({ url: `/pages/exam/result?paperId=${examStore.paperId}` })
}

const submitExam = async (forced = false) => {
  if (isSubmitting.value) {
    if (forced) watch(isSubmitting, pending => { if (!pending) completeExam() }, { once: true })
    else showToast({ title: '正在保存答案，请稍候', icon: 'none' })
    return
  }
  if (forced) {
    completeExam()
    return
  }

  const answered = examStore.answeredCount
  const unanswered = questions.value.length - answered
  const confirmed = await confirmAction({
    title: '确认交卷',
    content: unanswered > 0 ? t('还有 {n} 题未作答，确定交卷吗？', { n: unanswered }) : '已完成全部题目，确定交卷吗？',
  })
  if (confirmed) completeExam()
}

if (useUserStore().isLogin && (!examStore.paperId || questions.value.length === 0)) {
  showToast({ title: '请先完成组卷', icon: 'none' })
  setTimeout(() => uni.navigateBack(), 300)
}

onMounted(() => {
  if (examStore.restoredFromStorage) {
    showToast({ title: '已恢复上次答题进度', icon: 'none' })
    examStore.acknowledgeRestore()
  }
})
// #ifdef MP-WEIXIN
onShareAppMessage(createAppShareMessage)
// #endif
</script>

<style lang="scss" scoped>
.page {
  min-height: 100vh;
  padding-top: calc(88rpx + env(safe-area-inset-top));
  background: var(--app-bg);
}

.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12rpx;
  padding: 16rpx 20rpx;
  margin: 0 28rpx;
}

.top-action {
  flex: none;
}

.language-hint { display: block; margin-bottom: 20rpx; color: var(--app-text-weak); font-size: 24rpx; }
.question-language { display: flex; justify-content: flex-end; margin-bottom: 20rpx; }

.progress-info {
  flex: 1;
  text-align: center;
  font-size: 28rpx;
  font-weight: 600;
  color: var(--app-text);
}

.question-index {
  font-variant-numeric: tabular-nums;
}

.mode-badge {
  flex: none;
}

.progress-bar {
  height: 4rpx;
  margin: 14rpx 24rpx 0;
  background: var(--app-border);
  border-radius: 999px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: var(--app-primary);
  transition: width 0.25s ease;
}

.question-area {
  padding: 24rpx 28rpx;
}

.question-card {
  min-height: 0;
}

.empty-question {
  padding: 84rpx 20rpx;
  text-align: center;
  font-size: 28rpx;
  color: var(--app-text-weak);
}

.wrong-reason {
  margin-top: 24rpx;
}

.reason-label {
  display: block;
  margin-bottom: 12rpx;
  font-size: 24rpx;
  color: var(--app-text-weak);
}

.reason-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
}

.reason-tag {
  padding: 8rpx 18rpx;
  border-radius: 999px;
  background: var(--app-surface-quiet);
  border: 1rpx solid var(--app-border);
  font-size: 22rpx;
  color: var(--app-text-weak);
}

.reason-tag.selected {
  background: var(--app-accent-soft);
  border-color: rgba(217, 119, 6, 0.18);
  color: var(--app-accent);
}

.answer-sheet-mask {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.48);
  display: flex;
  align-items: flex-end;
  justify-content: center;
  z-index: 100;
}

.answer-sheet {
  width: 100%;
  padding: 28rpx 28rpx calc(32rpx + env(safe-area-inset-bottom));
  max-height: 80vh;
  overflow-y: auto;
  background: var(--app-surface);
  border-radius: 32rpx 32rpx 0 0;
}

.sheet-close {
  margin-top: 18rpx;
}

.bottom-bar {
  display: flex;
  align-items: center;
  gap: 12rpx;
  padding: 16rpx 20rpx calc(28rpx + env(safe-area-inset-bottom));
  margin: 0 28rpx 20rpx;
}

.bar-btn {
  flex: 1;
}
</style>
