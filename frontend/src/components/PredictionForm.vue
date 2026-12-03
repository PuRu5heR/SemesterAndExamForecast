<template>
  <form class="card form-card" @submit.prevent="handleSubmit">
    <h2>Параметры студента</h2>

    <!-- Переключатель режима шкалы -->
    <div class="control-group">
      <label class="group-label">Система оценивания:</label>
      <div class="toggle-buttons">
        <button
            type="button"
            :class="['toggle-btn', { active: mode === 'bsu' }]"
            @click="mode = 'bsu'"
        >
          Шкала БГУ (1–10)
        </button>
        <button
            type="button"
            :class="['toggle-btn', { active: mode === 'uci' }]"
            @click="mode = 'uci'"
        >
          Шкала UCI (0–20)
        </button>
      </div>
    </div>

    <!-- Переключатель ступени прогноза -->
    <div class="control-group">
      <label class="group-label">Ступень прогноза:</label>
      <div class="toggle-buttons">
        <button
            type="button"
            :class="['toggle-btn', { active: stage === 1 }]"
            @click="stage = 1"
        >
          Ступень 1 (начало семестра, без G1)
        </button>
        <button
            type="button"
            :class="['toggle-btn', { active: stage === 2 }]"
            @click="stage = 2"
        >
          Ступень 2 (после 1-го среза, с G1)
        </button>
      </div>
    </div>

    <!-- Поля режима БГУ -->
    <template v-if="mode === 'bsu'">
      <div class="field">
        <label for="attended">Посещено занятий (шт.):</label>
        <input id="attended" v-model.number="bsuForm.attended" type="number" min="0" required />
      </div>

      <div class="field">
        <label for="total_lectures">Всего занятий по плану (шт., > 0):</label>
        <input id="total_lectures" v-model.number="bsuForm.total_lectures" type="number" min="1" required />
      </div>

      <div class="field">
        <label for="studytime_hours">Самоподготовка в неделю (часов, ≥ 0):</label>
        <input id="studytime_hours" v-model.number="bsuForm.studytime_hours" type="number" step="0.5" min="0" required />
      </div>

      <div v-if="stage === 2" class="field">
        <label for="g1_bsu">Оценка за 1-й срез / коллоквиум (1–10 баллов БГУ):</label>
        <input id="g1_bsu" v-model.number="bsuForm.g1_bsu" type="number" min="1" max="10" required />
      </div>
    </template>

    <!-- Поля режима UCI -->
    <template v-else>
      <div class="field">
        <label for="absences">Количество пропусков (0–93):</label>
        <input id="absences" v-model.number="uciForm.absences" type="number" min="0" max="93" required />
      </div>

      <div class="field">
        <label for="studytime_cat">Категория времени учёбы (1: &lt;2ч, 2: 2–5ч, 3: 5–10ч, 4: &gt;10ч):</label>
        <select id="studytime_cat" v-model.number="uciForm.studytime_cat">
          <option :value="1">1 (&lt; 2 часов)</option>
          <option :value="2">2 (2–5 часов)</option>
          <option :value="3">3 (5–10 часов)</option>
          <option :value="4">4 (&gt; 10 часов)</option>
        </select>
      </div>

      <div v-if="stage === 2" class="field">
        <label for="g1_uci">Оценка G1 (0–20 баллов UCI):</label>
        <input id="g1_uci" v-model.number="uciForm.g1_uci" type="number" min="0" max="20" required />
      </div>
    </template>

    <!-- Общие поля -->
    <div class="field">
      <label for="failures">Число прошлых задолженностей (0–4):</label>
      <input id="failures" v-model.number="commonForm.failures" type="number" min="0" max="4" required />
    </div>

<!--    <div class="field">-->
<!--      <label for="higher">Планирует высшее образование (higher):</label>-->
<!--      <select id="higher" v-model="commonForm.higher">-->
<!--        <option value="yes">Да (yes)</option>-->
<!--        <option value="no">Нет (no)</option>-->
<!--      </select>-->
<!--    </div>-->

    <div v-if="localError" class="error-box">{{ localError }}</div>

    <button type="submit" class="submit-btn" :disabled="loading">
      {{ loading ? 'Выполняется расчёт...' : 'Спрогнозировать риск' }}
    </button>
  </form>
</template>

<script setup>
import { ref, reactive } from 'vue'

const props = defineProps({
  loading: { type: Boolean, default: false },
})

const emit = defineEmits(['submit-prediction'])

const mode = ref('bsu')
const stage = ref(1)
const localError = ref('')

const bsuForm = reactive({
  attended: 24,
  total_lectures: 30,
  studytime_hours: 4.0,
  g1_bsu: 6,
})

const uciForm = reactive({
  absences: 6,
  studytime_cat: 2,
  g1_uci: 11,
})

const commonForm = reactive({
  failures: 0,
  higher: 'yes',
})

function handleSubmit() {
  localError.value = ''

  if (mode.value === 'bsu') {
    if (bsuForm.attended > bsuForm.total_lectures) {
      localError.value = 'Посещённых занятий не может быть больше общего количества.'
      return
    }
    const payload = {
      mode: 'bsu',
      stage: stage.value,
      attended: bsuForm.attended,
      total_lectures: bsuForm.total_lectures,
      studytime_hours: bsuForm.studytime_hours,
      failures: commonForm.failures,
      higher: "yes",
    }
    if (stage.value === 2) {
      payload.g1_bsu = bsuForm.g1_bsu
    }
    emit('submit-prediction', payload)
  } else {
    const payload = {
      mode: 'uci',
      stage: stage.value,
      absences: uciForm.absences,
      studytime_cat: uciForm.studytime_cat,
      failures: commonForm.failures,
      higher: "yes",
    }
    if (stage.value === 2) {
      payload.g1_uci = uciForm.g1_uci
    }
    emit('submit-prediction', payload)
  }
}
</script>

<style scoped>
.card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 20px;
}
.control-group {
  margin-bottom: 16px;
}
.group-label {
  display: block;
  font-weight: 600;
  margin-bottom: 6px;
}
.toggle-buttons {
  display: flex;
  gap: 8px;
}
.toggle-btn {
  flex: 1;
  padding: 8px 12px;
  border: 1px solid #cbd5e1;
  background: #f8fafc;
  border-radius: 6px;
  cursor: pointer;
}
.toggle-btn.active {
  background: #1e40af;
  color: #ffffff;
  border-color: #1e40af;
}
.field {
  margin-bottom: 14px;
}
.field label {
  display: block;
  font-size: 0.9rem;
  margin-bottom: 4px;
  color: #334155;
}
.field input,
.field select {
  width: 100%;
  padding: 8px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  box-sizing: border-box;
}
.error-box {
  color: #b91c1c;
  background: #fef2f2;
  padding: 8px 12px;
  border-radius: 6px;
  margin-bottom: 12px;
  font-size: 0.9rem;
}
.submit-btn {
  width: 100%;
  padding: 10px;
  background: #2563eb;
  color: white;
  border: none;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
}
.submit-btn:disabled {
  background: #94a3b8;
  cursor: not-allowed;
}
</style>