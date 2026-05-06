import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'home', component: () => import('@/views/HomeView.vue') },
    { path: '/login', name: 'login', component: () => import('@/views/LoginView.vue') },
    { path: '/register', name: 'register', component: () => import('@/views/RegisterView.vue') },
    { path: '/problems', name: 'problems', component: () => import('@/views/ProblemListView.vue') },
    { path: '/problems/:id', name: 'problem-detail', component: () => import('@/views/ProblemDetailView.vue') },
    { path: '/submissions', name: 'submissions', component: () => import('@/views/SubmissionView.vue') },
    { path: '/leaderboard', name: 'leaderboard', component: () => import('@/views/LeaderboardView.vue') },
  ],
})

export default router
