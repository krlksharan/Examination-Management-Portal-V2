<script setup>
import { ref } from "vue";

const emit = defineEmits(["authenticated"]);

const activeTab = ref("login");
const loading = ref(false);
const errorMessage = ref("");
const successMessage = ref("");

const loginForm = ref({
  email: "",
  password: "",
});

const registerForm = ref(\
  full_name: "",
  email: "",
  password: "",
  phone_no: "",
  department: "",
});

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

    loginForm.value.password = "";
    emit("authenticated", {
      token: data.access_token,
      user: data.user,
    });
  } catch (err) {
    errorMessage.value = "Network error: backend server not reachable";
  } finally {
    loading.value = false;
  }
}

async function handleRegister() {
  errorMessage.value = "";
  successMessage.value = "";
  loading.value = true;

  try {
    const payload = {
      full_name: registerForm.value.full_name,
      email: registerForm.value.email,
      password: registerForm.value.password,
      phone_no: registerForm.value.phone_no || null,
      department: registerForm.value.department || null,
    };

    const res = await fetch("/api/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await res.json();

    if (!res.ok) {
      errorMessage.value = data.error || "Registration failed";
      return;
    }

    registerForm.value = {
      full_name: "",
      email: "",
      password: "",
      phone_no: "",
      department: "",
    };
    activeTab.value = "login";
    successMessage.value = "Student registration successful. Please log in.";
  } catch (err) {
    errorMessage.value = "Network error: backend server not reachable";
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <section>
    <p v-if="successMessage">{{ successMessage }}</p>
    <p v-if="errorMessage">{{ errorMessage }}</p>

    <div>
      <button type="button" @click="activeTab = 'login'; errorMessage = '';">
        Login
      </button>
      <button type="button" @click="activeTab = 'register'; errorMessage = '';">
        Student Register
      </button>
    </div>

    <form v-if="activeTab === 'login'" @submit.prevent="handleLogin">
      <div>
        <label for="login-email">Email</label>
        <input id="login-email" v-model="loginForm.email" type="email" required />
      </div>

      <div>
        <label for="login-password">Password</label>
        <input id="login-password" v-model="loginForm.password" type="password" required />
      </div>

      <button type="submit" :disabled="loading">
        {{ loading ? "Signing in..." : "Login" }}
      </button>
    </form>

    <form v-else @submit.prevent="handleRegister">
      <div>
        <label for="reg-name">Full Name</label>
        <input id="reg-name" v-model="registerForm.full_name" type="text" required />
      </div>

      <div>
        <label for="reg-email">Email</label>
        <input id="reg-email" v-model="registerForm.email" type="email" required />
      </div>

      <div>
        <label for="reg-password">Password</label>
        <input id="reg-password" v-model="registerForm.password" type="password" minlength="6" required />
      </div>

      <div>
        <label for="reg-phone">Phone No</label>
        <input id="reg-phone" v-model="registerForm.phone_no" type="text" />
      </div>

      <div>
        <label for="reg-dept">Department</label>
        <input id="reg-dept" v-model="registerForm.department" type="text" />
      </div>

      <button type="submit" :disabled="loading">
        {{ loading ? "Registering..." : "Register as Student" }}
      </button>
    </form>


  </section>
</template>