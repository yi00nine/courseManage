import { createRouter, createWebHistory, createWebHashHistory } from 'vue-router'
import Home from '@/page/Home.vue'
import User from '@/page/User.vue'
import Recharge from '@/page/Recharge.vue'
import Record from '@/page/Record.vue'
import Login from '@/page/Login.vue'
import Analyse from '../page/Analyse.vue'

const routes = [
  { path: '/', redirect: '/Home' },
  { path: '/Home', component: Home },
  { path: '/User', component: User },
  { path: '/Recharge', component: Recharge },
  { path: '/Record', component: Record },
  { path: '/Analyse', component: Analyse },
  { path: '/Login', component: Login }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router