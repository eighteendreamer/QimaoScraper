import { createRouter, createWebHistory } from 'vue-router'
import AllView from '../views/AllView.vue'
import AuthorView from '../views/AuthorView.vue'
import PlatformView from '../views/PlatformView.vue'
import ReaderView from '../views/ReaderView.vue'
import CapitalView from '../views/CapitalView.vue'

const routes = [
  {
    path: '/',
    name: 'all',
    component: AllView
  },
  {
    path: '/author',
    name: 'author',
    component: AuthorView
  },
  {
    path: '/platform',
    name: 'platform',
    component: PlatformView
  },
  {
    path: '/reader',
    name: 'reader',
    component: ReaderView
  },
  {
    path: '/capital',
    name: 'capital',
    component: CapitalView
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
