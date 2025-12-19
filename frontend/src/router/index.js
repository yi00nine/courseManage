import { createRouter, createWebHistory, createWebHashHistory } from 'vue-router'
import Home from '@/page/Home.vue'
import User from '@/page/User.vue'
import Recharge from '@/page/Recharge.vue'
import Record from '@/page/Record.vue'

const routes = [
  { path: '/', redirect: '/Home' },
  { path: '/Home', component: Home },
  { path: '/User', component: User },
  { path: '/Recharge', component: Recharge },
  { path: '/Record', component: Record },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router