
import { createApp } from 'vue'
import './style.css'
import 'amfe-flexible' // 移动端适配
import VueLazyload from 'vue-lazyload'


import Vant from 'vant'
import 'vant/lib/index.css'

import App from './App.vue'
import router from './router'

const app = createApp(App)

app.use(Vant)
app.use(router)
app.use(VueLazyload, {
  preLoad: 1.3,
  attempt: 2
})
app.mount('#app')
