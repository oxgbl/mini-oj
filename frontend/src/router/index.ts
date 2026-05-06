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
    { path: '/admin', name: 'admin', component: () => import('@/views/admin/AdminDashboard.vue') },
    { path: '/admin/problems', name: 'admin-problems', component: () => import('@/views/admin/ProblemManage.vue') },
    { path: '/admin/problems/new', name: 'admin-problem-new', component: () => import('@/views/admin/ProblemEditor.vue') },
    { path: '/admin/problems/:id/edit', name: 'admin-problem-edit', component: () => import('@/views/admin/ProblemEditor.vue') },
  ],
})

export default router
