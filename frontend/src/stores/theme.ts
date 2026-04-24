import { defineStore } from 'pinia'

export const useThemeStore = defineStore('theme', {
  state: () => ({
    isLight: false
  }),

  actions: {
    toggleTheme() {
      this.isLight = !this.isLight
      if (this.isLight) {
        document.documentElement.classList.add('light-theme')
      } else {
        document.documentElement.classList.remove('light-theme')
      }
      localStorage.setItem('theme', this.isLight ? 'light' : 'dark')
    },

    setTheme(theme: 'light' | 'dark') {
      this.isLight = theme === 'light'
      if (theme === 'light') {
        document.documentElement.classList.add('light-theme')
      } else {
        document.documentElement.classList.remove('light-theme')
      }
      localStorage.setItem('theme', theme)
    },

    initTheme() {
      const savedTheme = localStorage.getItem('theme')
      if (savedTheme === 'light') {
        this.setTheme('light')
      } else {
        this.setTheme('dark')
      }
    }
  }
})