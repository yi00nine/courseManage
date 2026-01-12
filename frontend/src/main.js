
import { createApp } from 'vue'
import './style.css'
import 'amfe-flexible' // 移动端适配


import Vant from 'vant'
import 'vant/lib/index.css'

import App from './App.vue'
import router from './router'

import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
const app = createApp(App)

app.use(Vant)
app.use(ElementPlus)
app.use(router)

app.mount('#app')
