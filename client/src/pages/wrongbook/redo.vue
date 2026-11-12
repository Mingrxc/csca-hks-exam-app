<template>
  <c-session-prompts route="pages/wrongbook/redo" />
  <c-auth-frame>
  <view class="page app-page">
    <view class="top-bar app-card">
      <t-button class="top-action" theme="default" variant="text" size="small" shape="round" @click="confirmExit">
        {{ t("退出") }}
      </t-button>
      <view class="progress-info">
        <text class="question-index">{{ questions.length ? currentIndex + 1 : 0 }} / {{ questions.length }}</text>
      </view>
      <t-tag theme="danger" variant="light" shape="round">{{ t("错题重做") }}</t-tag>
    </view>

    <view class="progress-bar">
      <view class="progress-fill" :style="{ width: progressPercent + '%' }"></view>
    </view>

    <view class="question-area">
      <view class="question-card app-card app-card-pad">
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
          @select="selectOption"
          @draft="answers[currentIndex] = $event"
          @submit="selectOption"
        />
        <view v-else class="empty-question">
          {{ isLoading ? t("加载错题中...") : t("暂无可重做错题") }}
        </view>
      </view>
    </view>

    <view class="bottom-bar app-card">
      <t-button class="bar-btn" theme="default" variant="outline" shape="round" :disabled="currentIndex === 0 || isLoading" @click="prevQuestion">
        {{ t("上一题") }}
      </t-button>
      <t-button
        v-if="currentIndex < questions.length - 1"
        class="bar-btn"
        theme="primary"
        shape="round"
        :disabled="isLoading"
        @click="nextQuestion"
      >
        {{ t("下一题") }}
      </t-button>
      <t-button class="bar-btn" theme="primary" shape="round" :disabled="isLoading || !questions.length" @click="finishRedo">
        {{ t("完成") }}
      </t-button>
    </view>
  </view>
  </c-auth-frame>
</template>

<script setup lang="ts">
import { showModal, showActionSheet } from '@/i18n/ui'
import { t } from '@/i18n'
import { usePageI18n } from '@/i18n/page'
import { computed, ref, watch, nextTick } from 'vue'
import { onShareAppMessage, onLoad } from '@dcloudio/uni-app'
import { createAppShareMessage } from '@/constants/share'
import { examApi } from '@/features/exam/api'
import { wrongBookApi } from '@/features/wrongbook/api'
import { toQuestion } from '@/api/contracts'
import { useQuestionLanguage } from '@/features/exam/useQuestionLanguage'
import { useExamStore } from '@/stores/exam'
import type { ExamType, Question } from '@/types/exam'

usePageI18n('pages/wrongbook/redo')

const examStore = useExamStore()
const currentIndex = ref(0)

watch(currentIndex, async () => {
  await nextTick()
  const pages = getCurrentPages()
  if (pages[pages.length - 1]?.route === 'pages/wrongbook/redo') {
    uni.pageScrollTo({ scrollTop: 0, duration: 0 })
  }
})

const answers = ref<Record<number, string>>({})
const showResult = ref<Record<number, boolean>>({})
const questions = ref<Question[]>([])
const paperId = ref<number | null>(null)
const isLoading = ref(false)
const isSubmitting = ref(false)
const questionStartedAt = ref(Date.now())
const elapsedSeconds = ref<Record<number, number>>({})

const currentQuestion = computed(() => questions.value[currentIndex.value] || null)
const { displayedQuestion, missingEnglish, toggleQuestionLanguage } = useQuestionLanguage(currentQuestion)
const progressPercent = computed(() => {
  if (!questions.value.length) return 0
  const answered = Object.keys(answers.value).length
  return Math.round((answered / questions.value.length) * 100)
})

const commitElapsedTime = () => {
  const index = currentIndex.value
  const elapsed = Math.max(0, Math.floor((Date.now() - questionStartedAt.value) / 1000))
  elapsedSeconds.value[index] = (elapsedSeconds.value[index] || 0) + elapsed
  questionStartedAt.value = Date.now()
  return elapsedSeconds.value[index]
}

const loadRedoPaper = async (examType: ExamType) => {
  if (isLoading.value) return

  isLoading.value = true
  try {
    const paper = await wrongBookApi.generateRedoPaper({ examType, limit: 20 })
    const mappedQuestions = paper.questions.map(toQuestion)
    paperId.value = paper.id
    questions.value = mappedQuestions
    currentIndex.value = 0
    answers.value = {}
    showResult.value = {}
    elapsedSeconds.value = {}
    examStore.setConfig({
      examType,
      questionCount: mappedQuestions.length,
      difficulty: 'all',
      strategy: 'knowledge',
      knowledgePoints: [],
      mode: 'practice',
      timeLimit: 0,
    })
    examStore.setPaper(paper.id, mappedQuestions)
    examStore.start()
    questionStartedAt.value = Date.now()
  } catch {
    questions.value = []
  } finally {
    isLoading.value = false
  }
}

const selectOption = async (key: string) => {
  if (!currentQuestion.value || !paperId.value || isSubmitting.value) return
  if (showResult.value[currentIndex.value]) return

  const index = currentIndex.value
  answers.value[index] = key
  examStore.setAnswer(index, key)
  isSubmitting.value = true

  try {
    const response = await examApi.submitAnswer({
      paperId: paperId.value,
      questionId: currentQuestion.value.id,
      userAnswer: key,
      timeSpent: commitElapsedTime(),
    })
    if (response.solution) Object.assign(questions.value[index], toQuestion(response.solution))
    examStore.markSubmitted(index, response.is_correct)
    examStore.persistProgress()
    showResult.value[index] = true
  } catch {
    delete answers.value[index]
    examStore.clearAnswer(index)
  } finally {
    isSubmitting.value = false
  }
}

const moveTo = (index: number) => {
  if (index < 0 || index >= questions.value.length || index === currentIndex.value) return
  commitElapsedTime()
  currentIndex.value = index
  examStore.setCurrentIndex(index)
}

const prevQuestion = () => moveTo(currentIndex.value - 1)
const nextQuestion = () => moveTo(currentIndex.value + 1)

const confirmExit = () => {
  showModal({
    title: '确认退出',
    content: '退出后当前重做进度将不会继续提交，确定退出吗？',
    success: (res: any) => {
      if (res.confirm) uni.navigateBack()
    },
  })
}

const finishRedo = () => {
  if (!paperId.value) {
    uni.navigateBack()
    return
  }
  commitElapsedTime()
  examStore.finish()
  uni.redirectTo({ url: `/pages/exam/result?paperId=${paperId.value}` })
}

const chooseExamType = () => {
  showActionSheet({
    itemList: ['CSCA 错题', 'HSK 错题'],
    success: ({ tapIndex }) => loadRedoPaper(tapIndex === 0 ? 'CSCA' : 'HKS'),
    fail: () => uni.navigateBack(),
  })
}

onLoad((query) => {
  if (query?.examType === 'CSCA' || query?.examType === 'HKS') {
    loadRedoPaper(query.examType)
    return
  }
  chooseExamType()
})
// #ifdef MP-WEIXIN
onShareAppMessage(createAppShareMessage)
// #endif
</script>

<style lang="scss" scoped>
.language-hint { display: block; margin-bottom: 20rpx; color: var(--app-text-weak); font-size: 24rpx; }
.question-language { display: flex; justify-content: flex-end; margin-bottom: 20rpx; }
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
