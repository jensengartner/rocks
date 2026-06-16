import { createRouter, createWebHistory } from 'vue-router'
import RockList from '../views/RockList.vue'
import RockDetail from '../views/RockDetail.vue'
import RockForm from '../views/RockForm.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'rock-list', component: RockList },
    { path: '/rocks/new', name: 'rock-new', component: RockForm },
    { path: '/rocks/:id', name: 'rock-detail', component: RockDetail, props: true },
    { path: '/rocks/:id/edit', name: 'rock-edit', component: RockForm, props: true },
  ],
})

export default router
