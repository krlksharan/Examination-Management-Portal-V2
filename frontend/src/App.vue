<script setup>
import { ref, computed } from "vue";
import AppHeader from "./components/AppHeader.vue";
import AppFooter from "./components/AppFooter.vue";
import AuthView from "./components/AuthView.vue";
import AdminDashboard from "./components/AdminDashboard.vue";
import ExaminerDashboard from "./components/ExaminerDashboard.vue";
import StudentDashboard from "./components/StudentDashboard.vue";

const token = ref(localStorage.getItem("emp_token") || "");
const currentUser = ref(
  JSON.parse(localStorage.getItem("emp_user") || "null")
);

const isAuthenticated = computed(() => Boolean(token.value && currentUser.value));

function handleAuthenticated(payload) {
  token.value = payload.token;
  currentUser.value = payload.user;
  localStorage.setItem("emp_token", payload.token);
  localStorage.setItem("emp_user", JSON.stringify(payload.user));
}

function handleLogout() {
  token.value = "";
  currentUser.value = null;
  localStorage.removeItem("emp_token");
  localStorage.removeItem("emp_user");
}

function handleProfileUpdated(updatedUser) {
  currentUser.value = updatedUser;
  localStorage.setItem("emp_user", JSON.stringify(updatedUser));
}
</script>

<template>
  <div class="container py-3">
    <AppHeader :user="currentUser" @logout="handleLogout" />

    <main>
      <section v-if="isAuthenticated">
        <AdminDashboard v-if="currentUser.role === 'admin'" :token="token" />

        <ExaminerDashboard v-else-if="currentUser.role === 'examiner'" :token="token" />

        <StudentDashboard
          v-else-if="currentUser.role === 'student'"
          :token="token"
          @profile-updated="handleProfileUpdated"
        />
      </section>

      <AuthView v-else @authenticated="handleAuthenticated" />
    </main>

    <AppFooter />
  </div>
</template>
