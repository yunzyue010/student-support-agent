import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/HomeView.vue'),
  },
  {
    path: '/chat',
    name: 'Chat',
    component: () => import('@/views/ChatView.vue'),
  },
  {
    path: '/chat-list',
    name: 'ChatList',
    component: () => import('@/views/ChatListView.vue'),
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/views/DashboardView.vue'),
  },
  // 学习模式路由（去除 studentId 参数）
  {
    path: '/learn',
    name: 'LearnMode',
    component: () => import('@/views/LearnMode.vue'),
  },
  {
    path: '/practice',
    name: 'PracticeMode',
    component: () => import('@/views/PracticeMode.vue'),
  },
  {
    path: '/test',
    name: 'TestMode',
    component: () => import('@/views/TestMode.vue'),
  },
  {
    path: '/review',
    name: 'ReviewMode',
    component: () => import('@/views/ReviewMode.vue'),
  },
  {
    path: '/graph',
    name: 'KnowledgeGraph',
    component: () => import('@/views/KnowledgeGraphView.vue'),
  },
  {
    path: '/path',
    name: 'LearningPath',
    component: () => import('@/views/LearningPathView.vue'),
  },
  // Phase 7: 教师团队可视化路由
  {
    path: '/team',
    name: 'TeachingTeam',
    component: () => import('@/views/TeachingTeamView.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
