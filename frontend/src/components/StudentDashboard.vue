<script setup>
import { ref, onMounted } from "vue";

const props = defineProps({
  token: {
    type: String,
    required: true,
  },
});

const emit = defineEmits(["profile-updated"]);

const activeTab = ref("exams");
const loading = ref(false);
const exporting = ref(false);
const errorMessage = ref("");
const successMessage = ref("");

const searchQuery = ref("");
const exams = ref([]);
const myBookings = ref([]);
const profile = ref({
  full_name: "",
  email: "",
  phone_no: "",
  department: "",
});

function authHeaders() {
  return {
    "Content-Type": "application/json",
    Authorization: `Bearer ${props.token}`,
  };
}

function clearAlerts() {
  errorMessage.value = "";
  successMessage.value = "";
}

async function fetchExams() {
  const query = searchQuery.value ? `?q=${encodeURIComponent(searchQuery.value)}` : "";
  const res = await fetch(`/api/student/exams${query}`, { headers: authHeaders() });
  if (res.ok) exams.value = await res.json();
}

async function fetchBookings() {
  const res = await fetch("/api/student/bookings", { headers: authHeaders() });
  if (res.ok) myBookings.value = await res.json();
}

async function fetchProfile() {
  const res = await fetch("/api/student/profile", { headers: authHeaders() });
  if (res.ok) profile.value = await res.json();
}

async function bookSlot(slotId) {
  clearAlerts();
  loading.value = true;
  try {
    const res = await fetch("/api/student/bookings", {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify({ slot_id: slotId }),
    });
    const data = await res.json();
    if (!res.ok) {
      errorMessage.value = data.error || "Failed to book slot";
      return;
    }
    successMessage.value = "Slot booked successfully!";
    await fetchExams();
    await fetchBookings();
  } finally {
    loading.value = false;
  }
}

async function cancelBooking(bookingId) {
  clearAlerts();
  const res = await fetch(`/api/student/bookings/${bookingId}/cancel`, {
    method: "PATCH",
    headers: authHeaders(),
  });
  const data = await res.json();
  if (!res.ok) {
    errorMessage.value = data.error || "Failed to cancel booking";
    return;
  }
  successMessage.value = "Booking cancelled!";
  await fetchExams();
  await fetchBookings();
}

async function exportCsv() {
  clearAlerts();
  exporting.value = true;
  try {
    const res = await fetch("/api/student/export-csv", {
      method: "POST",
      headers: authHeaders(),
    });
    const data = await res.json();
    if (!res.ok) {
      errorMessage.value = data.error || "Failed to start CSV export";
      exporting.value = false;
      return;
    }

    const interval = setInterval(async () => {
      try {
        const checkRes = await fetch(`/api/student/export-csv/${data.task_id}`, {
          headers: authHeaders(),
        });
        const statusData = await checkRes.json();

        if (statusData.status === "ready") {
          clearInterval(interval);
          exporting.value = false;

          const fileRes = await fetch(`/api/student/download-csv/${statusData.filename}`, {
            headers: authHeaders(),
          });
          const blob = await fileRes.blob();
          const url = window.URL.createObjectURL(blob);
          const a = document.createElement("a");
          a.href = url;
          a.download = statusData.filename;
          a.click();
          window.URL.revokeObjectURL(url);
          successMessage.value = "CSV downloaded!";
        } else if (statusData.status === "failed") {
          clearInterval(interval);
          exporting.value = false;
          errorMessage.value = "CSV export failed";
        }
      } catch {
        clearInterval(interval);
        exporting.value = false;
      }
    }, 1000);
  } catch {
    exporting.value = false;
    errorMessage.value = "Failed to export CSV";
  }
}

async function updateProfile() {
  clearAlerts();
  loading.value = true;
  try {
    const res = await fetch("/api/student/profile", {
      method: "PUT",
      headers: authHeaders(),
      body: JSON.stringify(profile.value),
    });
    const data = await res.json();
    if (!res.ok) {
      errorMessage.value = data.error || "Failed to update profile";
      return;
    }
    successMessage.value = "Profile updated!";
    if (data.user) emit("profile-updated", data.user);
  } finally {
    loading.value = false;
  }
}

function switchTab(tab) {
  clearAlerts();
  activeTab.value = tab;
  if (tab === "exams") fetchExams();
  else if (tab === "bookings") fetchBookings();
  else if (tab === "profile") fetchProfile();
}

onMounted(() => {
  fetchExams();
  fetchBookings();
  fetchProfile();
});
</script>

<template>
  <div class="mt-2">
    <div class="d-flex flex-wrap justify-content-between align-items-center mb-3 gap-2">
      <div>
        <h4 class="mb-0 text-primary">Student Dashboard</h4>
        <small class="text-muted">Browse examinations, book slots, track history, and view published results.</small>
      </div>

      <div class="btn-group" role="group">
        <button type="button" class="btn btn-sm" :class="activeTab === 'exams' ? 'btn-primary' : 'btn-outline-primary'"
          @click="switchTab('exams')">
          Available Exams ({{ exams.length }})
        </button>
        <button type="button" class="btn btn-sm"
          :class="activeTab === 'bookings' ? 'btn-primary' : 'btn-outline-primary'" @click="switchTab('bookings')">
          Bookings & Results ({{ myBookings.length }})
        </button>
        <button type="button" class="btn btn-sm"
          :class="activeTab === 'profile' ? 'btn-primary' : 'btn-outline-primary'" @click="switchTab('profile')">
          Profile
        </button>
      </div>
    </div>

    <div v-if="errorMessage" class="alert alert-danger py-2">{{ errorMessage }}</div>
    <div v-if="successMessage" class="alert alert-success py-2">{{ successMessage }}</div>

    <!-- TAB 1: AVAILABLE EXAMS & SLOTS -->
    <div v-if="activeTab === 'exams'">
      <div class="card shadow-sm mb-3">
        <div class="card-body py-2">
          <form @submit.prevent="fetchExams" class="d-flex gap-2">
            <input v-model="searchQuery" type="text" class="form-control form-control-sm"
              placeholder="Search by exam name or course code..." />
            <button type="submit" class="btn btn-primary btn-sm">Search</button>
          </form>
        </div>
      </div>

      <div v-if="exams.length === 0" class="card shadow-sm">
        <div class="card-body text-muted small">No examinations available right now.</div>
      </div>

      <div v-for="ex in exams" :key="ex.exam_id" class="card shadow-sm mb-3">
        <div class="card-body">
          <div class="d-flex justify-content-between align-items-start mb-2">
            <div>
              <h6 class="mb-1">
                <strong>{{ ex.course_code }}</strong> — {{ ex.exam_name }}
                <span class="badge bg-secondary ms-1 text-uppercase">{{ ex.exam_type }}</span>
              </h6>
              <small class="text-muted">
                Duration: {{ ex.duration_minutes }} mins | Max Marks: {{ ex.max_marks }}
                <span v-if="ex.instructions"> | {{ ex.instructions }}</span>
              </small>
            </div>
            <span v-if="ex.already_booked" class="badge bg-success">Slot Booked</span>
            <span v-else class="badge bg-info text-dark text-capitalize">{{ ex.status.replace('_', ' ') }}</span>
          </div>

          <div v-if="ex.slots.length === 0" class="text-muted small">
            No time slots created by examiners yet.
          </div>

          <table v-else class="table table-bordered table-sm align-middle mb-0 mt-2">
            <thead>
              <tr>
                <th>Examiner</th>
                <th>Date</th>
                <th>Time</th>
                <th>Seats</th>
                <th>Room / Link</th>
                <th style="width: 110px">Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="s in ex.slots" :key="s.slot_id">
                <td>{{ s.examiner_name }}</td>
                <td>{{ s.slot_date }}</td>
                <td>{{ s.start_time }} - {{ s.end_time }}</td>
                <td>{{ s.available_seats }} / {{ s.max_capacity }}</td>
                <td>
                  <a v-if="s.meeting_link && s.meeting_link.startsWith('http')" :href="s.meeting_link" target="_blank"
                    rel="noopener noreferrer" class="btn btn-outline-primary btn-sm">
                    Join Link
                  </a>
                  <span v-else>{{ s.meeting_link || "-" }}</span>
                </td>
                <td>
                  <button class="btn btn-primary btn-sm w-100"
                    :disabled="loading || ex.already_booked || s.available_seats <= 0 || ex.status !== 'booking_open' || s.status === 'cancelled'"
                    @click="bookSlot(s.slot_id)">
                    {{ ex.already_booked ? "Booked" : s.available_seats <= 0 ? "Full" : "Book Slot" }}
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 2: MY BOOKINGS & RESULTS -->
    <div v-else-if="activeTab === 'bookings'" class="card shadow-sm">
      <div class="card-body">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <h6 class="card-title mb-0">My Examination History & Results</h6>
          <button
            v-if="myBookings.length > 0"
            class="btn btn-outline-success btn-sm"
            :disabled="exporting"
            @click="exportCsv"
          >
            {{ exporting ? "Exporting..." : "Export CSV" }}
          </button>
        </div>

        <div v-if="myBookings.length === 0" class="text-muted small">You have not booked any slots yet.</div>

        <table v-else class="table table-bordered table-sm align-middle mb-0">
          <thead>
            <tr>
              <th>Examination</th>
              <th>Examiner</th>
              <th>Schedule</th>
              <th>Status</th>
              <th>Published Result</th>
              <th style="width: 110px">Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="b in myBookings" :key="b.booking_id">
              <td>
                <strong>{{ b.course_code }}</strong> - {{ b.exam_name }}
                <div v-if="b.meeting_link" class="small mt-1">
                  <a v-if="b.meeting_link.startsWith('http')" :href="b.meeting_link" target="_blank"
                    rel="noopener noreferrer">
                    Join Meeting
                  </a>
                  <span v-else class="text-muted">Room: {{ b.meeting_link }}</span>
                </div>
              </td>

              <td>{{ b.examiner_name }}</td>
              <td>{{ b.slot_date }} ({{ b.start_time }} - {{ b.end_time }})</td>
              <td>
                <span class="badge text-capitalize"
                  :class="b.status === 'completed' ? 'bg-success' : b.status === 'cancelled' ? 'bg-secondary' : 'bg-primary'">
                  {{ b.status }}
                </span>
              </td>
              <td>
                <div v-if="b.results_published && b.evaluated">
                  <strong>{{ b.total_marks }} / {{ b.max_marks }}</strong>
                  <div v-if="b.remarks" class="small text-muted">Remarks: {{ b.remarks }}</div>
                  <div v-if="b.rubric_scores.length" class="small text-muted">
                    <span v-for="(rs, idx) in b.rubric_scores" :key="idx">
                      {{ rs.criterion_name }}: {{ rs.marks_awarded }}/{{ rs.max_marks }}<span
                        v-if="idx < b.rubric_scores.length - 1">, </span>
                    </span>
                  </div>
                </div>
                <span v-else class="text-muted small">
                  {{ b.evaluated ? "Evaluated (Awaiting Publish)" : "Pending" }}
                </span>
              </td>
              <td>
                <button v-if="b.status === 'booked'" class="btn btn-outline-danger btn-sm"
                  @click="cancelBooking(b.booking_id)">
                  Cancel
                </button>
                <span v-else class="text-muted small">-</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- TAB 3: PROFILE -->
    <div v-else class="card shadow-sm">
      <div class="card-body">
        <h6 class="card-title mb-3">Update Student Profile</h6>
        <form @submit.prevent="updateProfile" class="row g-3" style="max-width: 540px">
          <div class="col-12">
            <label class="form-label small mb-1">Full Name</label>
            <input v-model="profile.full_name" type="text" class="form-control" required />
          </div>
          <div class="col-12">
            <label class="form-label small mb-1">Email (Read-only)</label>
            <input :value="profile.email" type="email" class="form-control" disabled />
          </div>
          <div class="col-md-6">
            <label class="form-label small mb-1">Phone Number</label>
            <input v-model="profile.phone_no" type="text" class="form-control" />
          </div>
          <div class="col-md-6">
            <label class="form-label small mb-1">Department</label>
            <input v-model="profile.department" type="text" class="form-control" />
          </div>
          <div class="col-12">
            <button type="submit" class="btn btn-primary btn-sm" :disabled="loading">Save Changes</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>
