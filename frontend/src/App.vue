<template>
  <div id="app">
    <el-container style="min-height: 100vh;">
      <el-header height="60px" style="background-color: #409EFF; color: white; display: flex; align-items: center; justify-content: space-between;">
        <h1 style="margin: 0; font-size: 20px;">短链接生成器</h1>
        <div>
          <el-button v-if="!isLoggedIn" type="primary" @click="showLoginDialog = true">登录</el-button>
          <template v-else>
            <el-button type="warning" @click="logout">退出</el-button>
            <el-button type="info" @click="showConsole = true">控制台</el-button>
          </template>
        </div>
      </el-header>
      <el-main>
        <!-- 首页：短链接生成 -->
        <div v-if="!showConsole" style="max-width: 800px; margin: 0 auto; padding: 40px 0;">
          <el-card shadow="hover">
            <template #header>
              <div class="card-header">
                <span>生成短链接</span>
              </div>
            </template>
            <el-form :model="form" label-width="80px">
              <el-form-item label="长链接">
                <el-input
                  v-model="form.url"
                  placeholder="请输入长链接，例如：https://example.com/abcdefg"
                  type="textarea"
                  :rows="3"
                  style="width: 100%;"
                ></el-input>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="generateShortLink" :loading="loading">生成</el-button>
              </el-form-item>
            </el-form>
            
            <!-- 生成结果 -->
            <el-alert
              v-if="shortCode"
              :title="`短链接：http://localhost:5000/${shortCode}`"
              type="success"
              show-icon
              style="margin-top: 20px;"
            >
              <template #default>
                <el-button type="text" @click="copyShortLink">复制链接</el-button>
              </template>
            </el-alert>
          </el-card>
        </div>
        
        <!-- 管理控制台 -->
        <div v-else style="max-width: 1200px; margin: 0 auto; padding: 20px 0;">
          <el-card shadow="hover" style="margin-bottom: 20px;">
            <template #header>
              <div class="card-header">
                <span>生成短链接</span>
              </div>
            </template>
            <el-form :model="consoleForm" label-width="80px">
              <el-form-item label="长链接">
                <el-input
                  v-model="consoleForm.url"
                  placeholder="请输入长链接，例如：https://example.com/abcdefg"
                  type="textarea"
                  :rows="2"
                  style="width: 100%;"
                ></el-input>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="consoleGenerateShortLink" :loading="consoleLoading">生成</el-button>
              </el-form-item>
            </el-form>
          </el-card>
          
          <el-card shadow="hover">
            <template #header>
              <div class="card-header">
                <span>短链接管理</span>
                <el-input
                  v-model="searchQuery"
                  placeholder="搜索原链接"
                  style="width: 300px;"
                  prefix-icon="el-icon-search"
                  @input="handleSearch"
                ></el-input>
              </div>
            </template>
            <el-table :data="links" style="width: 100%">
              <el-table-column prop="original_url" label="原链接" min-width="400"></el-table-column>
              <el-table-column prop="short_code" label="短码" width="100">
                <template #default="scope">
                  <a :href="`http://localhost:5000/${scope.row.short_code}`" target="_blank">
                    {{ scope.row.short_code }}
                  </a>
                </template>
              </el-table-column>
              <el-table-column prop="created_at" label="创建时间" width="180"></el-table-column>
              <el-table-column prop="visits" label="访问次数" width="100"></el-table-column>
              <el-table-column prop="is_active" label="状态" width="100">
                <template #default="scope">
                  <el-tag :type="scope.row.is_active ? 'success' : 'danger'">
                    {{ scope.row.is_active ? '活跃' : '已禁用' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="150">
                <template #default="scope">
                  <el-button
                    v-if="scope.row.is_active"
                    type="danger"
                    size="small"
                    @click="deleteLink(scope.row.id)"
                  >
                    禁用
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </div>
      </el-main>
    </el-container>
    
    <!-- 登录对话框 -->
    <el-dialog
      v-model="showLoginDialog"
      title="登录"
      width="400px"
    >
      <el-form :model="loginForm" label-width="80px">
        <el-form-item label="用户名">
          <el-input v-model="loginForm.username" placeholder="请输入用户名"></el-input>
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="loginForm.password" type="password" placeholder="请输入密码"></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showLoginDialog = false">取消</el-button>
          <el-button type="primary" @click="login" :loading="loginLoading">登录</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'App',
  data() {
    return {
      form: {
        url: ''
      },
      shortCode: '',
      loading: false,
      showLoginDialog: false,
      loginForm: {
        username: '',
        password: ''
      },
      loginLoading: false,
      isLoggedIn: false,
      showConsole: false,
      links: [],
      searchQuery: '',
      consoleForm: {
        url: ''
      },
      consoleLoading: false
    }
  },
  mounted() {
    this.checkLoginStatus()
  },
  methods: {
    // 检查登录状态
    async checkLoginStatus() {
      try {
        const response = await axios.get('/api/check_login')
        if (response.data.code === 0) {
          this.isLoggedIn = response.data.data.logged_in
        }
      } catch (error) {
        console.error('检查登录状态失败:', error)
      }
    },
    
    // 生成短链接
    async generateShortLink() {
      if (!this.form.url) {
        this.$message.error('请输入长链接')
        return
      }
      
      this.loading = true
      try {
        const response = await axios.post('/api/generate', { url: this.form.url })
        if (response.data.code === 0) {
          this.shortCode = response.data.data.short_code
          this.$message.success('短链接生成成功')
        } else {
          this.$message.error(response.data.msg)
        }
      } catch (error) {
        console.error('生成短链接失败:', error)
        this.$message.error('生成短链接失败，请稍后重试')
      } finally {
        this.loading = false
      }
    },
    
    // 复制短链接
    copyShortLink() {
      const shortLink = `http://localhost:5000/${this.shortCode}`
      navigator.clipboard.writeText(shortLink).then(() => {
        this.$message.success('链接已复制到剪贴板')
      })
    },
    
    // 控制台生成短链接
    async consoleGenerateShortLink() {
      if (!this.consoleForm.url) {
        this.$message.error('请输入长链接')
        return
      }
      
      this.consoleLoading = true
      try {
        const response = await axios.post('/api/generate', { url: this.consoleForm.url })
        if (response.data.code === 0) {
          const shortCode = response.data.data.short_code
          this.$message.success(`短链接生成成功：http://localhost:5000/${shortCode}`)
          this.consoleForm.url = ''
          this.getLinks()
        } else {
          this.$message.error(response.data.msg)
        }
      } catch (error) {
        console.error('生成短链接失败:', error)
        this.$message.error('生成短链接失败，请稍后重试')
      } finally {
        this.consoleLoading = false
      }
    },
    
    // 登录
    async login() {
      if (!this.loginForm.username || !this.loginForm.password) {
        this.$message.error('请输入用户名和密码')
        return
      }
      
      this.loginLoading = true
      try {
        const response = await axios.post('/api/login', this.loginForm)
        if (response.data.code === 0) {
          this.$message.success('登录成功')
          this.showLoginDialog = false
          this.isLoggedIn = true
        } else {
          this.$message.error(response.data.msg)
        }
      } catch (error) {
        console.error('登录失败:', error)
        this.$message.error('登录失败，请稍后重试')
      } finally {
        this.loginLoading = false
      }
    },
    
    // 退出
    async logout() {
      try {
        const response = await axios.post('/api/logout')
        if (response.data.code === 0) {
          this.$message.success('退出成功')
          this.isLoggedIn = false
          this.showConsole = false
        }
      } catch (error) {
        console.error('退出失败:', error)
      }
    },
    
    // 获取短链接列表
    async getLinks() {
      try {
        const response = await axios.get('/api/links', {
          params: { search: this.searchQuery }
        })
        if (response.data.code === 0) {
          this.links = response.data.data
        } else {
          this.$message.error(response.data.msg)
        }
      } catch (error) {
        console.error('获取短链接列表失败:', error)
      }
    },
    
    // 搜索
    handleSearch() {
      this.getLinks()
    },
    
    // 删除短链接（软删除）
    async deleteLink(id) {
      this.$confirm('确定要禁用此短链接吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          const response = await axios.delete(`/api/links/${id}`)
          if (response.data.code === 0) {
            this.$message.success('短链接已禁用')
            this.getLinks()
          } else {
            this.$message.error(response.data.msg)
          }
        } catch (error) {
          console.error('禁用短链接失败:', error)
          this.$message.error('禁用短链接失败，请稍后重试')
        }
      })
    }
  },
  watch: {
    // 当显示控制台时，获取短链接列表
    showConsole(newVal) {
      if (newVal) {
        this.getLinks()
      }
    }
  }
}
</script>

<style>
#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #2c3e50;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dialog-footer {
  width: 100%;
  display: flex;
  justify-content: flex-end;
}
</style>
