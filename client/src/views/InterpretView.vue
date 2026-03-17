<template>
  <div class="page">
    <div class="page-inner">

      <!-- Input section -->
      <div v-if="!result" class="section">
        <div class="section-header">
          <h2>Интерпретация ОАК</h2>
          <p>Введите значения из бланка анализа. Незаполненные поля не учитываются.</p>
        </div>

        <div class="card form-card">
          <div class="groups">
            <div v-for="group in GROUPS" :key="group.label" class="group">
              <div class="group-label">{{ group.label }}</div>
              <div class="grid">
                <div v-for="ind in group.items" :key="ind.code" class="field-item">
                  <label>
                    <span class="code">{{ ind.code }}</span>
                    <span class="name-hint">{{ ind.name }}</span>
                  </label>
                  <div class="input-wrap">
                    <input
                      v-model.number="form[ind.field]"
                      type="number"
                      step="any"
                      :placeholder="getNormRange(ind.code)"
                    />
                    <span class="unit">{{ ind.unit }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div v-if="error" class="error-msg">{{ error }}</div>

          <div class="form-footer">
            <button class="btn-ghost" @click="clearForm">Очистить</button>
            <button class="btn-primary" :disabled="loading" @click="submit">
              {{ loading ? 'Анализирую...' : 'Интерпретировать' }}
            </button>
          </div>
        </div>
      </div>

      <!-- Result section -->
      <div v-else class="section">
        <div class="section-header result-header">
          <div>
            <h2>Результат интерпретации</h2>
            <p>{{ formatDate(result.created_at) }}</p>
          </div>
          <button class="btn-ghost" @click="result = null">← Новый анализ</button>
        </div>

        <!-- Table of indicators -->
        <div class="card table-card">
          <table class="result-table">
            <thead>
              <tr>
                <th>Код</th>
                <th>Значение</th>
                <th>Норма</th>
                <th>Оценка</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in resultRows" :key="row.code">
                <td><span class="mono">{{ row.code }}</span></td>
                <td><span class="mono">{{ row.value }} {{ row.unit }}</span></td>
                <td class="muted mono">{{ row.min }} – {{ row.max }}</td>
                <td>
                  <span :class="`tag-${row.status}`">
                    {{ statusLabel(row.status) }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Conclusion -->
        <div class="card conclusion-card">
          <div class="conclusion-title">Заключение</div>
          <div class="conclusion-text">
            <p v-for="(line, i) in conclusionLines" :key="i" :class="line.startsWith('ПАТТЕРН') ? 'pattern-line' : ''">
              {{ line }}
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../api'

const norms = ref({})
const form = ref({})
const loading = ref(false)
const error = ref('')
const result = ref(null)

const GROUPS = [
  {
    label: 'Эритроцитарные показатели',
    items: [
      { code: 'RBC',    field: 'rbc',    name: 'Эритроциты',          unit: '10¹²/л' },
      { code: 'HGB',    field: 'hgb',    name: 'Гемоглобин',          unit: 'г/л'    },
      { code: 'HCT',    field: 'hct',    name: 'Гематокрит',          unit: '%'      },
      { code: 'MCV',    field: 'mcv',    name: 'Средний объём',        unit: 'фл'     },
      { code: 'MCH',    field: 'mch',    name: 'Сред. содержание Hb',  unit: 'пг'     },
      { code: 'MCHC',   field: 'mchc',   name: 'Сред. концентр. Hb',  unit: 'г/л'    },
      { code: 'RDW_CV', field: 'rdw_cv', name: 'Ширина распред. (CV)', unit: '%'      },
      { code: 'RDW_SD', field: 'rdw_sd', name: 'Ширина распред. (SD)', unit: 'фл'     },
    ]
  },
  {
    label: 'Лейкоцитарные показатели',
    items: [
      { code: 'WBC', field: 'wbc', name: 'Лейкоциты',   unit: '10⁹/л' },
      { code: 'NEU', field: 'neu', name: 'Нейтрофилы',  unit: '%'     },
      { code: 'LEU', field: 'leu', name: 'Лимфоциты',   unit: '%'     },
      { code: 'MON', field: 'mon', name: 'Моноциты',    unit: '%'     },
      { code: 'EOS', field: 'eos', name: 'Эозинофилы',  unit: '%'     },
      { code: 'BAS', field: 'bas', name: 'Базофилы',    unit: '%'     },
    ]
  },
  {
    label: 'Тромбоцитарные показатели',
    items: [
      { code: 'PLT', field: 'plt', name: 'Тромбоциты',  unit: '10⁹/л' },
      { code: 'MPV', field: 'mpv', name: 'Средний объём', unit: 'фл'  },
      { code: 'PDW', field: 'pdw', name: 'Разброс',     unit: '%'     },
      { code: 'PCT', field: 'pct', name: 'Тромбокрит',  unit: '%'     },
    ]
  }
]

onMounted(async () => {
  const { data } = await api.get('/norms')
  data.forEach(n => { norms.value[n.code] = n })
})

function getNormRange(code) {
  const n = norms.value[code]
  return n ? `${n.min_value} – ${n.max_value}` : ''
}

function clearForm() {
  form.value = {}
}

async function submit() {
  error.value = ''
  // check at least one value
  const hasValue = Object.values(form.value).some(v => v !== null && v !== undefined && v !== '')
  if (!hasValue) {
    error.value = 'Введите хотя бы одно значение показателя.'
    return
  }
  loading.value = true
  try {
    const payload = {}
    Object.keys(form.value).forEach(k => {
      if (form.value[k] !== null && form.value[k] !== undefined && form.value[k] !== '') {
        payload[k] = form.value[k]
      }
    })
    const { data } = await api.post('/analyses', payload)
    result.value = data
    form.value = {}
  } catch (e) {
    error.value = e.response?.data?.detail || 'Ошибка при отправке данных.'
  } finally {
    loading.value = false
  }
}

const resultRows = computed(() => {
  if (!result.value) return []
  const rows = []
  GROUPS.forEach(g => g.items.forEach(ind => {
    const val = result.value[ind.field]
    if (val === null || val === undefined) return
    const n = norms.value[ind.code]
    let status = 'norm'
    if (n) {
      if (val < n.min_value) status = 'below'
      else if (val > n.max_value) status = 'above'
    }
    rows.push({
      code: ind.code,
      value: val,
      unit: ind.unit,
      min: n?.min_value ?? '—',
      max: n?.max_value ?? '—',
      status
    })
  }))
  return rows
})

const conclusionLines = computed(() => {
  if (!result.value) return []
  return result.value.conclusion.split('\n\n').filter(Boolean)
})

function statusLabel(s) {
  return s === 'norm' ? 'Норма' : s === 'above' ? 'Выше нормы' : 'Ниже нормы'
}

function formatDate(dt) {
  return new Date(dt).toLocaleString('ru-RU')
}
</script>

<style scoped>
.page { padding: 32px 24px; }
.page-inner { max-width: 960px; margin: 0 auto; }

.section-header { margin-bottom: 20px; }
.section-header h2 { font-size: 20px; font-weight: 600; margin-bottom: 4px; }
.section-header p { color: var(--text-muted); font-size: 13px; }

.result-header { display: flex; align-items: flex-start; justify-content: space-between; }

.form-card { padding: 24px; }
.groups { display: flex; flex-direction: column; gap: 28px; }
.group-label {
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: .08em;
  color: var(--text-muted);
  margin-bottom: 12px;
}
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 12px;
}
.field-item label {
  display: flex;
  align-items: baseline;
  gap: 6px;
  margin-bottom: 5px;
}
.code {
  font-family: var(--mono);
  font-size: 12px;
  font-weight: 600;
  color: var(--accent);
}
.name-hint {
  font-size: 11px;
  color: var(--text-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 130px;
}
.input-wrap { position: relative; }
.input-wrap input { padding-right: 44px; }
.unit {
  position: absolute;
  right: 10px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 10px;
  color: var(--text-muted);
  pointer-events: none;
  font-family: var(--mono);
}

.form-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 24px;
  padding-top: 20px;
  border-top: 1px solid var(--border);
}

.error-msg {
  background: var(--above-bg);
  border: 1px solid rgba(248,113,113,0.3);
  color: var(--above);
  border-radius: 8px;
  padding: 10px 14px;
  font-size: 13px;
  margin-top: 16px;
}

/* Result table */
.table-card { padding: 0; overflow: hidden; margin-bottom: 16px; }
.result-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.result-table thead tr { border-bottom: 1px solid var(--border); }
.result-table th {
  padding: 12px 16px;
  text-align: left;
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: .06em;
  color: var(--text-muted);
}
.result-table td { padding: 10px 16px; border-bottom: 1px solid var(--border); }
.result-table tbody tr:last-child td { border-bottom: none; }
.result-table tbody tr:hover { background: var(--surface2); }
.mono { font-family: var(--mono); font-size: 12px; }
.muted { color: var(--text-muted); }

/* Conclusion */
.conclusion-card { padding: 20px 24px; }
.conclusion-title {
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: .08em;
  color: var(--text-muted);
  margin-bottom: 14px;
}
.conclusion-text { display: flex; flex-direction: column; gap: 10px; }
.conclusion-text p { font-size: 13px; line-height: 1.7; color: var(--text); }
.pattern-line {
  background: var(--accent-dim);
  border-left: 3px solid var(--accent);
  padding: 10px 14px;
  border-radius: 0 8px 8px 0;
  color: var(--text) !important;
}
</style>
