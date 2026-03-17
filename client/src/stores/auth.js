import { defineStore } from 'pinia'
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

export const useAuthStore = defineStore('auth', () => {
  // access token lives only in memory
  const accessToken = ref(null)
  const router = useRouter()

  function logout() {
    accessToken.value = null
    axios.post('/api/auth/logout', {}, { withCredentials: true })
    router.push('/login')
  }

  return { accessToken, logout }
})
