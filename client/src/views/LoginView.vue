<template>
  <div class="login-page">
    <div class="login-card card">
      <div class="login-header">
        <h1>ОАК <em>интерпретатор</em></h1>
        <p>Анализ крови — просто и понятно</p>
      </div>

      <!-- Tabs -->
      <div class="tabs">
        <button :class="['tab', mode === 'login' && 'tab--active']" @click="mode = 'login'">Войти</button>
        <button :class="['tab', mode === 'register' && 'tab--active']" @click="mode = 'register'">Зарегистрироваться</button>
      </div>

      <form @submit.prevent="submit">
        <div class="field">
          <label>Email</label>
          <input v-model="email" type="email" placeholder="example@mail.ru" required />
        </div>
        <div class="field">
          <label>Пароль</label>
          <input v-model="password" type="password" placeholder="••••••" required />
        </div>

        <div v-if="error" class="error-msg">{{ error }}</div>

        <button type="submit" class="btn-primary submit-btn" :disabled="loading">
          {{ loading ? 'Загрузка...' : (mode === 'login' ? 'Войти' : 'Создать аккаунт') }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { useAuthStore } from '../stores/auth'

const mode = ref('login')
const email = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)
const router = useRouter()
const auth = useAuthStore()

async function submit() {
  error.value = ''
  loading.value = true
  try {
    const endpoint = mode.value === 'login' ? '/api/auth/login' : '/api/auth/register'
    const { data } = await axios.post(endpoint, {
      email: email.value,
      password: password.value
    }, { withCredentials: true })
    auth.accessToken = data.access_token
    router.push('/interpret')
  } catch (e) {
    error.value = e.response?.data?.detail || 'Ошибка. Проверьте данные.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg);
  padding: 24px;
}
.login-card {
  width: 100%;
  max-width: 400px;
  padding: 36px 32px;
}
.login-header {
  text-align: center;
  margin-bottom: 28px;
}
.login-header h1 {
  font-size: 22px;
  font-weight: 600;
  margin-bottom: 6px;
}
.login-header em {
  font-style: normal;
  color: var(--accent);
}
.login-header p {
  font-size: 13px;
  color: var(--text-muted);
}
.tabs {
  display: flex;
  background: var(--surface2);
  border-radius: 8px;
  padding: 3px;
  margin-bottom: 24px;
}
.tab {
  flex: 1;
  background: transparent;
  color: var(--text-muted);
  padding: 7px;
  border-radius: 6px;
  font-size: 13px;
}
.tab--active {
  background: var(--surface);
  color: var(--text);
  box-shadow: 0 1px 4px rgba(0,0,0,0.3);
}
.field {
  margin-bottom: 16px;
}
.field label {
  display: block;
  font-size: 12px;
  color: var(--text-muted);
  margin-bottom: 6px;
  font-weight: 500;
}
.submit-btn {
  width: 100%;
  padding: 11px;
  margin-top: 8px;
  font-size: 14px;
}
.error-msg {
  background: var(--above-bg);
  border: 1px solid rgba(248,113,113,0.3);
  color: var(--above);
  border-radius: 8px;
  padding: 10px 14px;
  font-size: 13px;
  margin-bottom: 12px;
}
</style>
