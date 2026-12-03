<template>
  <div class="container">
    <header class="header">
      <h1>Прогноз академического риска студента</h1>
      <p class="subtitle">Курсовой проект ФПМИ БГУ (адаптация UCI Student Performance → 10-балльная шкала БГУ)</p>
      <p class="header-disclaimer">
        Модель обучена на данных португальских школьников (UCI, 2008), а не студентов БГУ; прогноз ориентировочный.
      </p>
    </header>

    <main class="grid">
      <PredictionForm :loading="loading" @submit-prediction="onPredict" />
      <ResultCard :result="predictionResult" :error="apiError" />
    </main>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import PredictionForm from './components/PredictionForm.vue'
import ResultCard from './components/ResultCard.vue'
import { predictRisk } from './services/api'

const loading = ref(false)
const predictionResult = ref(null)
const apiError = ref('')

async function onPredict(payload) {
  loading.value = true
  apiError.value = ''
  try {
    predictionResult.value = await predictRisk(payload)
  } catch (err) {
    apiError.value = err.response?.data?.detail || err.message || 'Не удалось связаться с сервером'
  } finally {
    loading.value = false
  }
}
</script>

<style>
body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: #f1f5f9;
  color: #0f172a;
  margin: 0;
  padding: 20px;
}
.container {
  max-width: 960px;
  margin: 0 auto;
}
.header {
  margin-bottom: 24px;
}
.header h1 {
  margin: 0 0 6px 0;
  font-size: 1.6rem;
}
.subtitle {
  margin: 0 0 6px 0;
  color: #475569;
}
.header-disclaimer {
  margin: 0;
  font-size: 0.85rem;
  color: #92400e;
}
.grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}
@media (max-width: 768px) {
  .grid {
    grid-template-columns: 1fr;
  }
}
</style>