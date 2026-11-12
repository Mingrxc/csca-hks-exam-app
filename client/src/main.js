import { createSSRApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import { activatePromptPage, deactivatePromptPage } from '@/features/user/sessionPrompts'

export function createApp() {
  const app = createSSRApp(App)
  app.use(createPinia())
  app.mixin({ onShow: activatePromptPage, onHide: deactivatePromptPage })
  return { app }
}
