<template>
  <div class="card result-card">
    <h2>Результат прогноза</h2>

    <div v-if="!result && !error" class="placeholder">
      Заполните параметры слева и нажмите «Спрогнозировать риск».
    </div>

    <div v-if="error" class="error-alert">
      <strong>Ошибка запроса:</strong> {{ error }}
    </div>

    <div v-if="result" class="result-content">
      <div class="metric-header">
        <span>Вероятность риска неуспеха ({{ result.target }}):</span>
        <strong>{{ percentage }}%</strong>
      </div>

      <!-- Progress bar -->
      <div class="progress-track">
        <div
            class="progress-fill"
            :class="riskClassColor"
            :style="{ width: `${percentage}%` }"
        ></div>
      </div>

      <div class="badge-row">
        <span>Уровень риска:</span>
        <span class="risk-badge" :class="riskClassColor">
          {{ riskLabel }}
        </span>
      </div>

      <div class="meta-info">
        <div><strong>Ступень модели:</strong> Ступень {{ result.model_stage }}</div>
        <div><strong>Версия маппинга:</strong> {{ result.mapping_version }}</div>
      </div>

      <div v-if="result.top_factors && result.top_factors.length" class="factors">
        <h3>Введённые ключевые показатели:</h3>
        <ul>
          <li v-for="f in result.top_factors" :key="f.feature">
            <strong>{{ f.note }} ({{ f.feature }}):</strong> {{ f.value }}
          </li>
        </ul>
      </div>

      <div class="disclaimer-box">
        {{ result.disclaimer }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  result: { type: Object, default: null },
  error: { type: String, default: '' },
})

const percentage = computed(() => {
  if (!props.result) return 0
  return Math.round(props.result.risk_probability * 1000) / 10
})

const riskClassColor = computed(() => {
  if (!props.result) return 'low'
  return props.result.risk_class
})

const riskLabel = computed(() => {
  if (!props.result) return ''
  const map = {
    low: 'Низкий (Low)',
    medium: 'Средний (Medium)',
    high: 'Высокий (High)',
  }
  return map[props.result.risk_class] || props.result.risk_class
})
</script>

<style scoped>
.card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 20px;
}
.placeholder {
  color: #64748b;
  padding: 24px 0;
}
.error-alert {
  background: #fef2f2;
  color: #b91c1c;
  padding: 12px;
  border-radius: 6px;
}
.metric-header {
  display: flex;
  justify-content: space-between;
  font-size: 1.05rem;
  margin-bottom: 8px;
}
.progress-track {
  width: 100%;
  height: 16px;
  background: #e2e8f0;
  border-radius: 8px;
  overflow: hidden;
  margin-bottom: 16px;
}
.progress-fill {
  height: 100%;
  transition: width 0.3s ease;
}
.progress-fill.low { background: #16a34a; }
.progress-fill.medium { background: #d97706; }
.progress-fill.high { background: #dc2626; }

.badge-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 14px;
}
.risk-badge {
  padding: 4px 10px;
  border-radius: 999px;
  color: #fff;
  font-weight: 600;
  font-size: 0.9rem;
}
.risk-badge.low { background: #16a34a; }
.risk-badge.medium { background: #d97706; }
.risk-badge.high { background: #dc2626; }

.meta-info {
  font-size: 0.9rem;
  color: #475569;
  margin-bottom: 14px;
}
.factors ul {
  padding-left: 18px;
  margin-top: 6px;
  font-size: 0.9rem;
}
.disclaimer-box {
  margin-top: 16px;
  padding: 10px 12px;
  background: #fffbeb;
  border-left: 4px solid #f59e0b;
  color: #92400e;
  font-size: 0.85rem;
}
</style>