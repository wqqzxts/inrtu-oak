<template>
  <div>
    <!-- Nav bar — only when logged in -->
    <nav v-if="auth.accessToken" class="navbar">
      <div class="navbar-inner">
        <span class="logo">ОАК <em>интерпретатор</em></span>
        <div class="nav-links">
          <router-link to="/interpret" class="nav-link" active-class="nav-link--active">
            Интерпретация
          </router-link>
          <router-link to="/history" class="nav-link" active-class="nav-link--active">
            История
          </router-link>
        </div>
        <button class="btn-ghost" style="font-size:12px; padding:6px 14px;" @click="auth.logout()">
          Выйти
        </button>
      </div>
    </nav>

    <main :class="auth.accessToken ? 'with-nav' : ''">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { useAuthStore } from './stores/auth'
const auth = useAuthStore()
</script>

<style scoped>
.navbar {
  position: fixed;
  top: 0; left: 0; right: 0;
  height: 56px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  z-index: 100;
  backdrop-filter: blur(8px);
}
.navbar-inner {
  max-width: 960px;
  margin: 0 auto;
  height: 100%;
  display: flex;
  align-items: center;
  gap: 32px;
  padding: 0 24px;
}
.logo {
  font-size: 15px;
  font-weight: 600;
  color: var(--text);
  white-space: nowrap;
}
.logo em {
  font-style: normal;
  color: var(--accent);
}
.nav-links {
  display: flex;
  gap: 4px;
  flex: 1;
}
.nav-link {
  padding: 6px 16px;
  border-radius: 8px;
  color: var(--text-muted);
  font-size: 13px;
  font-weight: 500;
  transition: color .2s, background .2s;
}
.nav-link:hover { color: var(--text); background: var(--surface2); }
.nav-link--active { color: var(--accent); background: var(--accent-dim); }
.with-nav { padding-top: 56px; }
main { min-height: 100vh; }
</style>
