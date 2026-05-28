<template>
  <a-layout style="min-height: 100vh">
    <a-layout-sider width="220" style="background-color: #545c64">
      <div style="padding: 20px; color: white; font-size: 20px; font-weight: bold">
        <TrophyOutlined style="margin-right: 8px" />智能教学
      </div>
      <a-menu
        v-model:selectedKeys="selectedKeys"
        mode="inline"
        theme="dark"
        @click="handleMenuClick"
      >
        <a-menu-item key="/">
          <HomeOutlined />
          <span>首页</span>
        </a-menu-item>
        <a-menu-item key="/team">
          <TeamOutlined />
          <span>教师团队</span>
        </a-menu-item>
        <a-menu-item key="/dashboard">
          <BarChartOutlined />
          <span>数据报表</span>
        </a-menu-item>
      </a-menu>
    </a-layout-sider>

    <a-layout-content style="padding: 0;">
      <router-view />
    </a-layout-content>
  </a-layout>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { HomeOutlined, BarChartOutlined, TrophyOutlined, TeamOutlined } from '@ant-design/icons-vue'

const route = useRoute()
const router = useRouter()
const selectedKeys = ref<string[]>([route.path])

watch(
  () => route.path,
  (newPath) => {
    selectedKeys.value = [newPath]
  }
)

const handleMenuClick = ({ key }: { key: string }) => {
  router.push(key)
}
</script>

<style>
body {
  margin: 0;
  padding: 0;
  font-family: Arial, sans-serif;
}

#app {
  margin: 0;
  padding: 0;
}
</style>
