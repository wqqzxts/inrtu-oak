<template>
  <div class="page">
    <div class="page-inner">
      <div class="section-header">
        <div>
          <h2>История анализов</h2>
          <p>Все ранее сохранённые результаты</p>
        </div>
        <button
          v-if="analyses.length"
          class="btn-primary export-btn"
          :disabled="exporting"
          @click="exportExcel"
        >
          {{ exporting ? 'Формирую...' : '↓ Экспорт в Excel' }}
        </button>
      </div>

      <!-- Loading -->
      <div v-if="loading" class="empty-state">
        <span class="spinner" />
        Загрузка...
      </div>

      <!-- Empty -->
      <div v-else-if="!analyses.length" class="empty-state">
        <div class="empty-icon">🩸</div>
        <p>Нет сохранённых анализов</p>
        <router-link to="/interpret">
          <button class="btn-primary" style="margin-top:12px">Добавить первый</button>
        </router-link>
      </div>

      <!-- List -->
      <div v-else class="list">
        <div
          v-for="analysis in analyses"
          :key="analysis.id"
          class="card item-card"
          @click="toggleExpand(analysis.id)"
        >
          <div class="item-header">
            <div class="item-meta">
              <span class="item-date">{{ formatDate(analysis.created_at) }}</span>
              <div class="item-tags">
                <span
                  v-for="row in getSummaryTags(analysis)"
                  :key="row.code"
                  :class="`tag-${row.status}`"
                >
                  {{ row.code }}
                </span>
                <span v-if="!getSummaryTags(analysis).length" class="tag-norm">Все в норме</span>
              </div>
            </div>
            <div class="item-actions" @click.stop>
              <button class="btn-danger" style="padding:5px 12px; font-size:12px" @click="deleteAnalysis(analysis.id)">
                Удалить
              </button>
              <span class="chevron" :class="expanded === analysis.id ? 'chevron--open' : ''">›</span>
            </div>
          </div>

          <!-- Expanded detail -->
          <div v-if="expanded === analysis.id" class="item-detail" @click.stop>
            <table class="detail-table">
              <thead>
                <tr>
                  <th>Код</th>
                  <th>Значение</th>
                  <th>Норма</th>
                  <th>Оценка</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="row in getRows(analysis)" :key="row.code">
                  <td><span class="mono">{{ row.code }}</span></td>
                  <td><span class="mono">{{ row.value }} {{ row.unit }}</span></td>
                  <td class="muted mono">{{ row.min }} – {{ row.max }}</td>
                  <td><span :class="`tag-${row.status}`">{{ statusLabel(row.status) }}</span></td>
                </tr>
              </tbody>
            </table>
            <div class="conclusion-block">
              <div class="conclusion-title">Заключение</div>
              <p
                v-for="(line, i) in analysis.conclusion.split('\n\n').filter(Boolean)"
                :key="i"
                :class="['conclusion-line', line.startsWith('ПАТТЕРН') ? 'pattern-line' : '']"
              >{{ line }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'

const analyses = ref([])
const loading = ref(true)
const exporting = ref(false)
const expanded = ref(null)
const norms = ref({})

const FIELD_MAP = [
  { code: 'RBC',    field: 'rbc',    unit: '10¹²/л' },
  { code: 'HGB',    field: 'hgb',    unit: 'г/л'    },
  { code: 'HCT',    field: 'hct',    unit: '%'      },
  { code: 'MCV',    field: 'mcv',    unit: 'фл'     },
  { code: 'MCH',    field: 'mch',    unit: 'пг'     },
  { code: 'MCHC',   field: 'mchc',   unit: 'г/л'    },
  { code: 'RDW_CV', field: 'rdw_cv', unit: '%'      },
  { code: 'RDW_SD', field: 'rdw_sd', unit: 'фл'     },
  { code: 'WBC',    field: 'wbc',    unit: '10⁹/л'  },
  { code: 'NEU',    field: 'neu',    unit: '%'      },
  { code: 'LEU',    field: 'leu',    unit: '%'      },
  { code: 'MON',    field: 'mon',    unit: '%'      },
  { code: 'EOS',    field: 'eos',    unit: '%'      },
  { code: 'BAS',    field: 'bas',    unit: '%'      },
  { code: 'PLT',    field: 'plt',    unit: '10⁹/л'  },
  { code: 'MPV',    field: 'mpv',    unit: 'фл'     },
  { code: 'PDW',    field: 'pdw',    unit: '%'      },
  { code: 'PCT',    field: 'pct',    unit: '%'      },
]

onMounted(async () => {
  const [a, n] = await Promise.all([
    api.get('/analyses'),
    api.get('/norms')
  ])
  analyses.value = a.data
  n.data.forEach(norm => { norms.value[norm.code] = norm })
  loading.value = false
})

function toggleExpand(id) {
  expanded.value = expanded.value === id ? null : id
}

function getRows(analysis) {
  return FIELD_MAP
    .filter(m => analysis[m.field] !== null && analysis[m.field] !== undefined)
    .map(m => {
      const val = analysis[m.field]
      const n = norms.value[m.code]
      let status = 'norm'
      if (n) {
        if (val < n.min_value) status = 'below'
        else if (val > n.max_value) status = 'above'
      }
      return { code: m.code, value: val, unit: m.unit, min: n?.min_value ?? '—', max: n?.max_value ?? '—', status }
    })
}

function getSummaryTags(analysis) {
  return getRows(analysis).filter(r => r.status !== 'norm').slice(0, 5)
}

async function deleteAnalysis(id) {
  if (!confirm('Удалить запись?')) return
  await api.delete(`/analyses/${id}`)
  analyses.value = analyses.value.filter(a => a.id !== id)
  if (expanded.value === id) expanded.value = null
}

async function exportExcel() {
  exporting.value = true
  try {
    const response = await api.get('/analyses/export', { responseType: 'blob' })
    const url = URL.createObjectURL(response.data)
    const a = document.createElement('a')
    a.href = url
    a.download = 'analyses.xlsx'
    a.click()
    URL.revokeObjectURL(url)
  } finally {
    exporting.value = false
  }
}

function statusLabel(s) {
  return s === 'norm' ? 'Норма' : s === 'above' ? 'Выше' : 'Ниже'
}

function formatDate(dt) {
  return new Date(dt).toLocaleString('ru-RU')
}
</script>

<style scoped>
.page { padding: 32px 24px; }
.page-inner { max-width: 960px; margin: 0 auto; }

.section-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 24px;
  flex-wrap: wrap;
  gap: 12px;
}
.section-header h2 { font-size: 20px; font-weight: 600; margin-bottom: 4px; }
.section-header p { color: var(--text-muted); font-size: 13px; }

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 80px 24px;
  color: var(--text-muted);
  font-size: 14px;
}
.empty-icon { font-size: 36px; }

.spinner {
  width: 20px; height: 20px;
  border: 2px solid var(--border);
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: spin .7s linear infinite;
  display: inline-block;
}
@keyframes spin { to { transform: rotate(360deg); } }

.list { display: flex; flex-direction: column; gap: 10px; }

.item-card {
  padding: 16px 20px;
  cursor: pointer;
  transition: border-color .2s;
}
.item-card:hover { border-color: var(--accent); }

.item-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.item-meta { display: flex; flex-direction: column; gap: 6px; }
.item-date { font-family: var(--mono); font-size: 12px; color: var(--text-muted); }
.item-tags { display: flex; flex-wrap: wrap; gap: 5px; }
.item-actions { display: flex; align-items: center; gap: 10px; flex-shrink: 0; }

.chevron {
  font-size: 20px;
  color: var(--text-muted);
  transition: transform .2s;
  display: inline-block;
}
.chevron--open { transform: rotate(90deg); }

.item-detail {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid var(--border);
}

.detail-table { width: 100%; border-collapse: collapse; font-size: 13px; margin-bottom: 16px; }
.detail-table th {
  padding: 8px 12px;
  text-align: left;
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: .06em;
  color: var(--text-muted);
  border-bottom: 1px solid var(--border);
}
.detail-table td { padding: 8px 12px; border-bottom: 1px solid var(--border); }
.detail-table tbody tr:last-child td { border-bottom: none; }
.mono { font-family: var(--mono); font-size: 12px; }
.muted { color: var(--text-muted); }

.conclusion-block { margin-top: 12px; }
.conclusion-title {
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: .08em;
  color: var(--text-muted);
  margin-bottom: 10px;
}
.conclusion-line { font-size: 13px; line-height: 1.7; margin-bottom: 8px; }
.pattern-line {
  background: var(--accent-dim);
  border-left: 3px solid var(--accent);
  padding: 8px 12px;
  border-radius: 0 6px 6px 0;
}
</style>
