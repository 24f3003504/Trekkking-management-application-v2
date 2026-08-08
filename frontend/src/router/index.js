import { createRouter, createWebHistory } from "vue-router";
import { isLoggedIn, getRole } from "../auth";
import Login from "../views/Login.vue";
import Register from "../views/Register.vue";
import TrekkerDashboard from "../views/TrekkerDashboard.vue";
import AdminDashboard from "../views/AdminDashboard.vue";
import StaffDashboard from "../views/StaffDashboard.vue";

const routes = [
  { path: "/", redirect: "/login" },
  { path: "/login", component: Login },
  { path: "/register", component: Register },
  { path: "/trekker", component: TrekkerDashboard, meta: { role: "trekker" } },
  { path: "/admin", component: AdminDashboard, meta: { role: "admin" } },
  { path: "/staff", component: StaffDashboard, meta: { role: "staff" } },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to, from, next) => {
  const requiresAuth = to.meta.role;
  if (requiresAuth) {
    if (!isLoggedIn()) {
      next("/login");
    } else if (to.meta.role !== getRole()) {
      next("/login");
    } else {
      next();
    }
  } else {
    next();
  }
});

export default router;
