<script setup>
import { ref, onMounted } from "vue";

const props = defineProps({
  token: {
    type: String,
    required: true,
  },
});

const activeTab = ref("courses");
const loading = ref(false);
const errorMessage = ref("");
const successMessage = ref("");

// Data lists
const courses = ref([]);
const examinations = ref([]);
const rubrics = ref([]);
const examiners = ref([]);
const duties = ref([]);
const bookingsOverview = ref([]);

// Forms
const courseForm = ref({ course_code: "", course_name: "", description: "" });
const examForm = ref({
  course_id: "",
  exam_name: "",
  exam_type: "quiz_1",
  duration_minutes: 15,
  max_marks: 100,
  status: "booking_open",
  instructions: "",
});
const selectedExamIdForRubric = ref("");
const rubricForm = ref({ criterion_name: "", max_marks: 20, weightage: 1.0, description: "" });
const examinerForm = ref({ full_name: "", email: "", password: "", department: "", designation: "" });
const dutyForm = ref({ exam_id: "", examiner_id: "" });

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

// ==================== COURSES ====================
async function fetchCourses() {
  try {
    const res = await fetch("/api/admin/courses", { headers: authHeaders() });
    const data = await res.json();
    if (!res.ok) {
      errorMessage.value = data.error || data.msg || "Failed to load courses";
      return;
    }
    courses.value = data;
  } catch {
    errorMessage.value = "Network error while loading courses";
  }
}

async function createCourse() {
  clearAlerts();
  loading.value = true;
  try {
    const res = await fetch("/api/admin/courses", {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify(courseForm.value),
    });
    const data = await res.json();
    if (!res.ok) {
      errorMessage.value = data.error || "Failed to create course";
      return;
    }
    successMessage.value = "Course created successfully!";
    courseForm.value = { course_code: "", course_name: "", description: "" };
    await fetchCourses();
  } finally {
    loading.value = false;
  }
}

async function deleteCourse(courseId) {
  clearAlerts();
  const res = await fetch(`/api/admin/courses/${courseId}`, {
    method: "DELETE",
    headers: authHeaders(),
  });
  const data = await res.json();
  if (!res.ok) {
    errorMessage.value = data.error || "Failed to delete course";
    return;
  }
  successMessage.value = "Course deleted!";
  await fetchCourses();
}

// ==================== EXAMINATIONS ====================
async function fetchExaminations() {
  const res = await fetch("/api/admin/examinations", { headers: authHeaders() });
  if (res.ok) {
    examinations.value = await res.json();
  }
}

async function createExamination() {
  clearAlerts();
  loading.value = true;
  try {
    const res = await fetch("/api/admin/examinations", {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify(examForm.value),
    });
    const data = await res.json();
    if (!res.ok) {
      errorMessage.value = data.error || "Failed to create examination";
      return;
    }
    successMessage.value = "Examination created successfully!";
    examForm.value = {
      course_id: "",
      exam_name: "",
      exam_type: "viva",
      duration_minutes: 15,
      max_marks: 100,
      status: "booking_open",
      instructions: "",
    };
    await fetchExaminations();
  } finally {
    loading.value = false;
  }
}

async function updateExamStatus(examId, newStatus) {
  clearAlerts();
  const res = await fetch(`/api/admin/examinations/${examId}/status`, {
    method: "PUT",
    headers: authHeaders(),
    body: JSON.stringify({ status: newStatus }),
  });
  const data = await res.json();
  if (!res.ok) {
    errorMessage.value = data.error || "Failed to update status";
    return;
  }
  successMessage.value = "Examination status updated!";
  await fetchExaminations();
}

async function deleteExamination(examId) {
  clearAlerts();
  const res = await fetch(`/api/admin/examinations/${examId}`, {
    method: "DELETE",
    headers: authHeaders(),
  });
  const data = await res.json();
  if (!res.ok) {
    errorMessage.value = data.error || "Failed to delete examination";
    return;
  }
  successMessage.value = "Examination deleted!";
  await fetchExaminations();
}

// ==================== RUBRICS ====================
async function fetchRubrics() {
  if (!selectedExamIdForRubric.value) {
    rubrics.value = [];
    return;
  }
  const res = await fetch(`/api/admin/examinations/${selectedExamIdForRubric.value}/rubrics`, {
    headers: authHeaders(),
  });
  if (res.ok) {
    rubrics.value = await res.json();
  }
}

async function createRubric() {
  clearAlerts();
  if (!selectedExamIdForRubric.value) {
    errorMessage.value = "Please select an examination first";
    return;
  }
  const res = await fetch(`/api/admin/examinations/${selectedExamIdForRubric.value}/rubrics`, {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify(rubricForm.value),
  });
  const data = await res.json();
  if (!res.ok) {
    errorMessage.value = data.error || "Failed to add rubric";
    return;
  }
  successMessage.value = "Rubric criterion added!";
  rubricForm.value = { criterion_name: "", max_marks: 20, weightage: 1.0, description: "" };
  await fetchRubrics();
}

async function deleteRubric(rubricId) {
  clearAlerts();
  const res = await fetch(`/api/admin/rubrics/${rubricId}`, {
    method: "DELETE",
    headers: authHeaders(),
  });
  if (res.ok) {
    successMessage.value = "Rubric deleted!";
    await fetchRubrics();
  }
}

// ==================== EXAMINERS & DUTIES ====================
async function fetchExaminersAndDuties() {
  const [exRes, dutyRes] = await Promise.all([
    fetch("/api/admin/examiners", { headers: authHeaders() }),
    fetch("/api/admin/duties", { headers: authHeaders() }),
  ]);
  if (exRes.ok) examiners.value = await exRes.json();
  if (dutyRes.ok) duties.value = await dutyRes.json();
}

async function createExaminer() {
  clearAlerts();
  const res = await fetch("/api/admin/examiners", {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify(examinerForm.value),
  });
  const data = await res.json();
  if (!res.ok) {
    errorMessage.value = data.error || "Failed to create examiner";
    return;
  }
  successMessage.value = "Examiner account created!";
  examinerForm.value = { full_name: "", email: "", password: "", department: "", designation: "" };
  await fetchExaminersAndDuties();
}

async function assignDuty() {
  clearAlerts();
  const res = await fetch("/api/admin/duties", {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify(dutyForm.value),
  });
  const data = await res.json();
  if (!res.ok) {
    errorMessage.value = data.error || "Failed to assign duty";
    return;
  }
  successMessage.value = "Examiner assigned successfully!";
  dutyForm.value = { exam_id: "", examiner_id: "" };
  await fetchExaminersAndDuties();
}

async function removeDuty(dutyId) {
  clearAlerts();
  const res = await fetch(`/api/admin/duties/${dutyId}`, {
    method: "DELETE",
    headers: authHeaders(),
  });
  if (res.ok) {
    successMessage.value = "Duty removed!";
    await fetchExaminersAndDuties();
  }
}

// ==================== BOOKINGS & RESULTS ====================
async function fetchBookingsOverview() {
  const res = await fetch("/api/admin/results-overview", { headers: authHeaders() });
  if (res.ok) bookingsOverview.value = await res.json();
}

async function publishResults(examId) {
  clearAlerts();
  const res = await fetch(`/api/admin/examinations/${examId}/publish-results`, {
    method: "POST",
    headers: authHeaders(),
  });
  const data = await res.json();
  if (!res.ok) {
    errorMessage.value = data.error || "Failed to publish results";
    return;
  }
  successMessage.value = data.message || "Results published!";
  await fetchExaminations();
  await fetchBookingsOverview();
}

function switchTab(tab) {
  clearAlerts();
  activeTab.value = tab;
  if (tab === "courses") fetchCourses();
  if (tab === "exams") {
    fetchCourses();
    fetchExaminations();
  }
  if (tab === "rubrics") fetchExaminations();
  if (tab === "examiners") {
    fetchExaminations();
    fetchExaminersAndDuties();
  }
  if (tab === "results") {
    fetchExaminations();
    fetchBookingsOverview();
  }
}

onMounted(() => {
  fetchCourses();
  fetchExaminations();
});
</script>

<template>
  <div class="mt-2">
    <div class="d-flex flex-wrap justify-content-between align-items-center mb-3 gap-2">
      <div>
        <h4 class="mb-0 text-primary">Admin Dashboard</h4>
        <small class="text-muted">Manage courses, examinations, rubrics, examiners, slots, bookings, and results.</small>
      </div>

      <div class="btn-group flex-wrap" role="group">
        <button
          type="button"
          class="btn btn-sm"
          :class="activeTab === 'courses' ? 'btn-primary' : 'btn-outline-primary'"
          @click="switchTab('courses')"
        >
          Courses
        </button>
        <button
          type="button"
          class="btn btn-sm"
          :class="activeTab === 'exams' ? 'btn-primary' : 'btn-outline-primary'"
          @click="switchTab('exams')"
        >
          Examinations
        </button>
        <button
          type="button"
          class="btn btn-sm"
          :class="activeTab === 'rubrics' ? 'btn-primary' : 'btn-outline-primary'"
          @click="switchTab('rubrics')"
        >
          Rubrics
        </button>
        <button
          type="button"
          class="btn btn-sm"
          :class="activeTab === 'examiners' ? 'btn-primary' : 'btn-outline-primary'"
          @click="switchTab('examiners')"
        >
          Examiners & Duties
        </button>
        <button
          type="button"
          class="btn btn-sm"
          :class="activeTab === 'results' ? 'btn-primary' : 'btn-outline-primary'"
          @click="switchTab('results')"
        >
          Bookings & Results
        </button>
      </div>
    </div>

    <div v-if="errorMessage" class="alert alert-danger py-2">{{ errorMessage }}</div>
    <div v-if="successMessage" class="alert alert-success py-2">{{ successMessage }}</div>

    <!-- TAB 1: COURSES -->
    <div v-if="activeTab === 'courses'">
      <div class="card shadow-sm mb-4">
        <div class="card-body">
          <h6 class="card-title mb-3">Add New Course</h6>
          <form @submit.prevent="createCourse" class="row g-2">
            <div class="col-md-3">
              <input v-model="courseForm.course_code" type="text" class="form-control" placeholder="Course Code (e.g. CS101)" required />
            </div>
            <div class="col-md-4">
              <input v-model="courseForm.course_name" type="text" class="form-control" placeholder="Course Name" required />
            </div>
            <div class="col-md-3">
              <input v-model="courseForm.description" type="text" class="form-control" placeholder="Description (optional)" />
            </div>
            <div class="col-md-2">
              <button type="submit" class="btn btn-primary w-100" :disabled="loading">Add Course</button>
            </div>
          </form>
        </div>
      </div>

      <div class="card shadow-sm">
        <div class="card-body">
          <h6 class="card-title mb-3">Existing Courses</h6>
          <div v-if="courses.length === 0" class="text-muted small">No courses added yet.</div>
          <table v-else class="table table-bordered table-sm align-middle mb-0">
            <thead>
              <tr>
                <th>Code</th>
                <th>Course Name</th>
                <th>Description</th>
                <th>Status</th>
                <th style="width: 90px">Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="c in courses" :key="c.course_id">
                <td><strong>{{ c.course_code }}</strong></td>
                <td>{{ c.course_name }}</td>
                <td>{{ c.description || "-" }}</td>
                <td><span class="badge bg-success">{{ c.status }}</span></td>
                <td>
                  <button class="btn btn-outline-danger btn-sm" @click="deleteCourse(c.course_id)">Delete</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 2: EXAMINATIONS -->
    <div v-else-if="activeTab === 'exams'">
      <div class="card shadow-sm mb-4">
        <div class="card-body">
                    <h6 class="card-title mb-3">Create New Examination</h6>
          <form @submit.prevent="createExamination" class="row g-2">
            <div class="col-md-3">
              <label class="form-label small mb-1">Course</label>
              <select v-model="examForm.course_id" class="form-select" required>
                <option value="">Select Course</option>
                <option v-for="c in courses" :key="c.course_id" :value="c.course_id">
                  {{ c.course_code }} - {{ c.course_name }}
                </option>
              </select>
            </div>

            <div class="col-md-3">
              <label class="form-label small mb-1">Exam Name</label>
              <input
                v-model="examForm.exam_name"
                type="text"
                class="form-control"
                placeholder="e.g. Quiz 1"
                required
              />
            </div>

            <div class="col-md-2">
              <label class="form-label small mb-1">Exam Type</label>
              <select v-model="examForm.exam_type" class="form-select">
                <option value="quiz_1">Quiz 1</option>
                <option value="quiz_2">Quiz 2</option>
                <option value="end_term">End Term</option>
                <option value="viva">Viva</option>
              </select>
            </div>

            <div class="col-md-2">
              <label class="form-label small mb-1">Duration (mins)</label>
              <input
                v-model.number="examForm.duration_minutes"
                type="number"
                min="5"
                class="form-control"
                required
              />
            </div>

            <div class="col-md-2">
              <label class="form-label small mb-1">Max Marks</label>
              <input
                v-model.number="examForm.max_marks"
                type="number"
                min="1"
                class="form-control"
                required
              />
            </div>

            <div class="col-md-10">
              <label class="form-label small mb-1">Instructions (optional)</label>
              <input
                v-model="examForm.instructions"
                type="text"
                class="form-control"
                placeholder="Enter exam instructions"
              />
            </div>

            <div class="col-md-2 d-flex align-items-end">
              <button type="submit" class="btn btn-primary w-100" :disabled="loading">
                Create Exam
              </button>
            </div>
          </form>

        </div>
      </div>

      <div class="card shadow-sm">
        <div class="card-body">
          <h6 class="card-title mb-3">Scheduled Examinations</h6>
          <div v-if="examinations.length === 0" class="text-muted small">No examinations created yet.</div>
          <table v-else class="table table-bordered table-sm align-middle mb-0">
            <thead>
              <tr>
                <th>Course</th>
                <th>Exam Name</th>
                <th>Type</th>
                <th>Duration / Marks</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="ex in examinations" :key="ex.exam_id">
                <td><strong>{{ ex.course_code }}</strong></td>
                <td>{{ ex.exam_name }}</td>
                <td class="text-uppercase">{{ ex.exam_type }}</td>
                <td>{{ ex.duration_minutes }} min | {{ ex.max_marks }} marks</td>
                <td>
                  <select
                    :value="ex.status"
                    @change="updateExamStatus(ex.exam_id, $event.target.value)"
                    class="form-select form-select-sm"
                  >
                    <option value="draft">draft</option>
                    <option value="slot_creation">slot_creation</option>
                    <option value="booking_open">booking_open</option>
                    <option value="closed">closed</option>
                    <option value="completed">completed</option>
                  </select>
                </td>
                <td>
                  <button class="btn btn-outline-danger btn-sm" @click="deleteExamination(ex.exam_id)">Delete</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 3: RUBRICS -->
    <div v-else-if="activeTab === 'rubrics'">
      <div class="card shadow-sm mb-4">
        <div class="card-body">
          <h6 class="card-title mb-3">Manage Examination Rubrics</h6>
          <div class="mb-3">
            <select v-model="selectedExamIdForRubric" @change="fetchRubrics" class="form-select">
              <option value="">-- Select Examination to Manage Rubrics --</option>
              <option v-for="ex in examinations" :key="ex.exam_id" :value="ex.exam_id">
                {{ ex.course_code }} - {{ ex.exam_name }} (Max: {{ ex.max_marks }})
              </option>
            </select>
          </div>

          <form v-if="selectedExamIdForRubric" @submit.prevent="createRubric" class="row g-2">
            <div class="col-md-4">
              <input v-model="rubricForm.criterion_name" type="text" class="form-control" placeholder="Criterion (e.g. Conceptual Clarity)" required />
            </div>
            <div class="col-md-2">
              <input v-model.number="rubricForm.max_marks" type="number" min="1" class="form-control" placeholder="Max Marks" required />
            </div>
            <div class="col-md-4">
              <input v-model="rubricForm.description" type="text" class="form-control" placeholder="Description (optional)" />
            </div>
            <div class="col-md-2">
              <button type="submit" class="btn btn-primary w-100">Add Rubric</button>
            </div>
          </form>
        </div>
      </div>

      <div v-if="selectedExamIdForRubric" class="card shadow-sm">
        <div class="card-body">
          <h6 class="card-title mb-3">Rubric Criteria</h6>
          <div v-if="rubrics.length === 0" class="text-muted small">No rubric criteria defined for this examination yet.</div>
          <table v-else class="table table-bordered table-sm align-middle mb-0">
            <thead>
              <tr>
                <th>Criterion</th>
                <th>Max Marks</th>
                <th>Description</th>
                <th style="width: 90px">Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="r in rubrics" :key="r.rubric_id">
                <td><strong>{{ r.criterion_name }}</strong></td>
                <td>{{ r.max_marks }}</td>
                <td>{{ r.description || "-" }}</td>
                <td>
                  <button class="btn btn-outline-danger btn-sm" @click="deleteRubric(r.rubric_id)">Delete</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 4: EXAMINERS & DUTIES -->
    <div v-else-if="activeTab === 'examiners'">
      <div class="row g-3 mb-4">
        <div class="col-md-6">
          <div class="card shadow-sm h-100">
            <div class="card-body">
              <h6 class="card-title mb-3">Create Examiner Account</h6>
              <form @submit.prevent="createExaminer" class="row g-2">
                <div class="col-md-6">
                  <input v-model="examinerForm.full_name" type="text" class="form-control" placeholder="Full Name" required />
                </div>
                <div class="col-md-6">
                  <input v-model="examinerForm.email" type="email" class="form-control" placeholder="Email" required />
                </div>
                <div class="col-md-4">
                  <input v-model="examinerForm.password" type="password" class="form-control" placeholder="Password (min 6)" required />
                </div>
                <div class="col-md-4">
                  <input v-model="examinerForm.department" type="text" class="form-control" placeholder="Department" />
                </div>
                <div class="col-md-4">
                  <input v-model="examinerForm.designation" type="text" class="form-control" placeholder="Designation" />
                </div>
                <div class="col-12">
                  <button type="submit" class="btn btn-primary btn-sm">Add Examiner</button>
                </div>
              </form>
            </div>
          </div>
        </div>

        <div class="col-md-6">
          <div class="card shadow-sm h-100">
            <div class="card-body">
              <h6 class="card-title mb-3">Assign Examiner Duty</h6>
              <form @submit.prevent="assignDuty" class="row g-2">
                <div class="col-12">
                  <select v-model="dutyForm.exam_id" class="form-select" required>
                    <option value="">Select Examination</option>
                    <option v-for="ex in examinations" :key="ex.exam_id" :value="ex.exam_id">
                      {{ ex.course_code }} - {{ ex.exam_name }}
                    </option>
                  </select>
                </div>
                <div class="col-12">
                  <select v-model="dutyForm.examiner_id" class="form-select" required>
                    <option value="">Select Examiner</option>
                    <option v-for="u in examiners" :key="u.user_id" :value="u.user_id">
                      {{ u.full_name }} ({{ u.email }})
                    </option>
                  </select>
                </div>
                <div class="col-12">
                  <button type="submit" class="btn btn-primary btn-sm">Assign Duty</button>
                </div>
              </form>
            </div>
          </div>
        </div>
      </div>

      <div class="card shadow-sm">
        <div class="card-body">
          <h6 class="card-title mb-3">Assigned Examiner Duties</h6>
          <div v-if="duties.length === 0" class="text-muted small">No examiner duties assigned yet.</div>
          <table v-else class="table table-bordered table-sm align-middle mb-0">
            <thead>
              <tr>
                <th>Examination</th>
                <th>Examiner Name</th>
                <th>Email</th>
                <th style="width: 90px">Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="d in duties" :key="d.duty_id">
                <td>{{ d.exam_name }}</td>
                <td>{{ d.examiner_name }}</td>
                <td>{{ d.examiner_email }}</td>
                <td>
                  <button class="btn btn-outline-danger btn-sm" @click="removeDuty(d.duty_id)">Remove</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- TAB 5: BOOKINGS & RESULTS -->
    <div v-else-if="activeTab === 'results'">
      <div class="card shadow-sm mb-4">
        <div class="card-body">
          <h6 class="card-title mb-3">Publish Examination Results</h6>
          <div class="d-flex flex-wrap gap-2">
            <button
              v-for="ex in examinations"
              :key="ex.exam_id"
              class="btn btn-sm"
              :class="ex.results_published ? 'btn-success' : 'btn-outline-primary'"
              @click="publishResults(ex.exam_id)"
            >
              {{ ex.results_published ? `Published: ${ex.exam_name}` : `Publish Results: ${ex.exam_name}` }}
            </button>
          </div>
        </div>
      </div>

      <div class="card shadow-sm">
        <div class="card-body">
          <h6 class="card-title mb-3">Student Bookings & Evaluations</h6>
          <div v-if="bookingsOverview.length === 0" class="text-muted small">No student bookings yet.</div>
          <table v-else class="table table-bordered table-sm align-middle mb-0">
            <thead>
              <tr>
                <th>Examination</th>
                <th>Student</th>
                <th>Slot Date</th>
                <th>Booking</th>
                <th>Marks</th>
                <th>Result Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="b in bookingsOverview" :key="b.booking_id">
                <td>{{ b.exam_name }}</td>
                <td>{{ b.student_name }} ({{ b.student_email }})</td>
                <td>{{ b.slot_date }}</td>
                <td><span class="badge bg-info text-dark">{{ b.booking_status }}</span></td>
                <td>{{ b.total_marks !== null ? b.total_marks : "-" }}</td>
                <td><span class="badge bg-secondary">{{ b.evaluation_status }}</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>
