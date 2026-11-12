import { computed, type Ref } from 'vue'
import { useExamStore } from '@/stores/exam'
import type { Question } from '@/types/exam'

export function useQuestionLanguage(currentQuestion: Ref<Question | null>) {
  const examStore = useExamStore()
  const displayedQuestion = computed(() => {
    const question = currentQuestion.value
    if (examStore.questionLanguage !== 'English' || question?.examType !== 'CSCA') return question
    const english = question.translations?.English
    return english ? { ...english, isFavorite: question.isFavorite, selfScore: question.selfScore,
      evaluationStatus: question.evaluationStatus } : question
  })
  const missingEnglish = computed(() => examStore.questionLanguage === 'English'
    && currentQuestion.value?.examType === 'CSCA' && !currentQuestion.value.translations?.English)
  const toggleQuestionLanguage = () => examStore.setQuestionLanguage(
    examStore.questionLanguage === 'English' ? 'Chinese' : 'English')
  return { displayedQuestion, missingEnglish, toggleQuestionLanguage }
}
