import { requireLogin } from '@/shared/auth/navigation'
import { sessionGeneration } from '@/shared/auth/session'
import { useUserStore } from '@/stores/user'
import { showToast } from '@/i18n/ui'
import { t } from '@/i18n'
import type { ExamType, Question } from '@/types/exam'

export interface QuestionPrefill {
  content: string
  context: string
  examType: ExamType
}

let pending: { ownerId: number; generation: number; payload: QuestionPrefill } | null = null

export async function openQuestionChat(question: Question) {
  if (!await requireLogin(() => openQuestionChat(question))) return
  const user = useUserStore()
  const context = [question.bankId, question.stem,
    ...question.options.map(option => `${option.key}. ${option.text || t('图片选项')}`),
    question.answer ? `${t('参考答案')}：${question.answer}` : '',
    question.analysis ? `${t('解析')}：${question.analysis}` : '',
  ].filter(Boolean).join('\n\n')
  if (context.length > 12000) {
    showToast({ title: '题目内容过长，请复制需要讲解的部分到 AI问答', icon: 'none' })
    return
  }
  pending = { ownerId: user.userInfo.id, generation: sessionGeneration(), payload: {
    content: t('请讲解这道题的思路和判断依据。'), context, examType: question.examType,
  } }
  uni.switchTab({ url: '/pages/ai/index' })
}

export function takeQuestionPrefill(ownerId: number): QuestionPrefill | null {
  const current = pending
  pending = null
  return current?.ownerId === ownerId && current.generation === sessionGeneration() ? current.payload : null
}
