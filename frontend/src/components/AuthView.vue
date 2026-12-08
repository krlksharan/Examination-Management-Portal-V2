<script setup>
import { ref } from "vue";

const emit = defineEmits(["authenticated"]);

const mode = ref("login"); // 'login' | 'register'
const loading = ref(false);
const errorMessage = ref("");
const successMessage = ref("");

const loginForm = ref({
  email: "",
  password: "",
});

const registerForm = ref({
  full_name: "",
  email: "",
  password: "",
  phone_no: "",
  department: "",
});

function switchMode(newMode) {
  mode.value = newMode;
  errorMessage.value = "";
  successMessage.value = "";
}

async function handleLogin() {
  errorMessage.value = "";
  successMessage.value = "";
  loading.value = true;

  try {
    const res = await fetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(loginForm.value),
    });
    const data = await res.json();

    if (!res.ok) {
      errorMessage.value = data.error || "Login failed";
      return;
    }

    emit("authenticated", {
      token: data.access_token,
      user: data.user,
    });
  } catch {
    errorMessage.value = "Network error while logging in";
  } finally {
    loading.value = false;
  }
}

async function handleRegister() {
  errorMessage.value = "";
  successMessage.value = "";
  loading.value = true;

  try {
    const res = await fetch("/api/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(registerForm.value),
    });
    const data = await res.json();

    if (!res.ok) {
      errorMessage.value = data.error || "Registration failed";
      return;
    }

    successMessage.value = "Registration successful! Please log in with your credentials.";
    loginForm.value.email = registerForm.value.email;
    registerForm.value = { full_name: "", email: "", password: "", phone_no: "", department: "" };
    mode.value = "login";
  } catch {
    errorMessage.value = "Network error during registration";
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="row justify-content-center my-4">
    <div class="col-md-6 col-lg-5">
      <div class="card shadow-sm border-0">
        <div class="card-body p-4">
          <div class="btn-group w-100 mb-4" role="group">
            <button
              type="button"
              class="btn"
              :class="mode === 'login' ? 'btn-primary' : 'btn-outline-primary'"
              @click="switchMode('login')"
            >
              Login
            </button>
            <button
              type="button"
              class="btn"
              :class="mode === 'register' ? 'btn-primary' : 'btn-outline-primary'"
              @click="switchMode('register')"
            >
              Student Register
            </button>
          </div>

          <div v-if="errorMessage" class="alert alert-danger py-2 small">
            {{ errorMessage }}
          </div>
          <div v-if="successMessage" class="alert alert-success py-2 small">
            {{ successMessage }}
          </div>

          <!-- LOGIN FORM -->
          <form v-if="mode === 'login'" @submit.prevent="handleLogin">
            <h5 class="mb-3 text-center">Sign In to Portal</h5>

            <div class="mb-3">
              <label class="form-label">Email Address</label>
              <input
                v-model="loginForm.email"
                type="email"
                class="form-control"
                placeholder="Enter your email"
                required
              />
            </div>

            <div class="mb-3">
              <label class="form-label">Password</label>
              <input
                v-model="loginForm.password"
                type="password"
                class="form-control"
                placeholder="Enter your password"
                required
              />
            </div>

            <button type="submit" class="btn btn-primary w-100" :disabled="loading">
              {{ loading ? "Signing in..." : "Login" }}
            </button>
          </form>

          <!-- STUDENT REGISTRATION FORM -->
          <form v-else @submit.prevent="handleRegister">
            <h5 class="mb-3 text-center">Create Student Account</h5>

            <div class="mb-2">
              <label class="form-label">Full Name</label>
              <input
                v-model="registerForm.full_name"
                type="text"
                class="form-control"
                placeholder="Enter full name"
                required
              />
            </div>

            <div class="mb-2">
              <label class="form-label">Email Address</label>
              <input
                v-model="registerForm.email"
                type="email"
                class="form-control"
                placeholder="Enter email"
                required
              />
            </div>

            <div class="mb-2">
              <label class="form-label">Password</label>
              <input
                v-model="registerForm.password"
                type="password"
                class="form-control"
                placeholder="Minimum 6 characters"
                minlength="6"
                required
              />
            </div>

            <div class="row g-2 mb-3">
              <div class="col-md-6">
                <label class="form-label">Phone Number</label>
                <input
                  v-model="registerForm.phone_no"
                  type="text"
                  class="form-control"
                  placeholder="Optional"
                />
              </div>
              <div class="col-md-6">
                <label class="form-label">Department</label>
                <input
                  v-model="registerForm.department"
                  type="text"
                  class="form-control"
                  placeholder="e.g. CSE"
                />
              </div>
            </div>

            <button type="submit" class="btn btn-primary w-100" :disabled="loading">
              {{ loading ? "Registering..." : "Register as Student" }}
            </button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>
