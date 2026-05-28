<template>
  <div class="mindmap-container">
    <v-chart class="mindmap-chart" :option="chartOption" autoresize />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { TreeChart } from 'echarts/charts'
import { TooltipComponent } from 'echarts/components'

use([CanvasRenderer, TreeChart, TooltipComponent])

const props = defineProps<{
  data: {
    root: string
    branches: Array<{
      name: string
      children: string[]
    }>
  }
}>()

const chartOption = computed(() => {
  if (!props.data) return {}

  // 转换为Echarts Tree格式
  const treeData = {
    name: props.data.root,
    children: props.data.branches.map(branch => ({
      name: branch.name,
      children: branch.children.map(child => ({
        name: child,
        value: 1
      }))
    }))
  }

  return {
    tooltip: {
      trigger: 'item',
      triggerOn: 'mousemove'
    },
    series: [
      {
        type: 'tree',
        data: [treeData],
        top: '10%',
        left: '10%',
        bottom: '10%',
        right: '10%',
        symbolSize: 12,
        label: {
          position: 'left',
          verticalAlign: 'middle',
          align: 'right',
          fontSize: 14
        },
        leaves: {
          label: {
            position: 'right',
            verticalAlign: 'middle',
            align: 'left'
          }
        },
        emphasis: {
          focus: 'descendant'
        },
        expandAndCollapse: true,
        animationDuration: 550,
        animationDurationUpdate: 750,
        initialTreeDepth: 3
      }
    ]
  }
})
</script>

<style scoped>
.mindmap-container {
  width: 100%;
  height: 500px;
}

.mindmap-chart {
  width: 100%;
  height: 100%;
}
</style>
