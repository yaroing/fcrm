import { Navigate, Route, Routes } from "react-router-dom";

import PublicLayout from "@/components/PublicLayout";
import AdminLayout from "@/components/AdminLayout";
import ProtectedRoute from "@/components/ProtectedRoute";

import HomePage from "@/pages/public/HomePage";
import FeedbackFormPage from "@/pages/public/FeedbackFormPage";
import ConfirmationPage from "@/pages/public/ConfirmationPage";
import TrackPage from "@/pages/public/TrackPage";
import LoginPage from "@/pages/admin/LoginPage";
import DashboardPage from "@/pages/admin/DashboardPage";
import IntakePage from "@/pages/admin/IntakePage";
import FeedbackListPage from "@/pages/admin/FeedbackListPage";
import FeedbackDetailPage from "@/pages/admin/FeedbackDetailPage";
import PseaPage from "@/pages/admin/PseaPage";
import SettingsPage from "@/pages/admin/SettingsPage";
import UsersPage from "@/pages/admin/UsersPage";
import ProgramsPage from "@/pages/admin/ProgramsPage";
import LocationsPage from "@/pages/admin/LocationsPage";
import SlaPage from "@/pages/admin/SlaPage";
import KeywordsPage from "@/pages/admin/KeywordsPage";

export default function AppRoutes() {
  return (
    <Routes>
      {/* --- Public (sans login) --- */}
      <Route element={<PublicLayout />}>
        <Route index element={<HomePage />} />
        <Route path="/feedback/new" element={<FeedbackFormPage />} />
        <Route path="/feedback/confirmation" element={<ConfirmationPage />} />
        <Route path="/feedback/track" element={<TrackPage />} />
        <Route path="/feedback/track/:trackingCode" element={<TrackPage />} />
      </Route>

      {/* --- Login admin --- */}
      <Route path="/admin/login" element={<LoginPage />} />

      {/* --- Admin (auth requise) --- */}
      <Route element={<ProtectedRoute />}>
        <Route element={<AdminLayout />}>
          <Route path="/admin/dashboard" element={<DashboardPage />} />
          <Route path="/admin/intake" element={<IntakePage />} />
          <Route path="/admin/feedbacks" element={<FeedbackListPage />} />
          <Route path="/admin/feedbacks/:id" element={<FeedbackDetailPage />} />
        </Route>
      </Route>

      {/* --- Module PSEA (PSEA_FOCAL_POINT + ADMIN uniquement) --- */}
      <Route element={<ProtectedRoute roles={["PSEA_FOCAL_POINT", "ADMIN"]} />}>
        <Route element={<AdminLayout />}>
          <Route path="/admin/psea" element={<PseaPage />} />
        </Route>
      </Route>

      {/* --- Administration (ADMIN uniquement) --- */}
      <Route element={<ProtectedRoute roles={["ADMIN"]} />}>
        <Route element={<AdminLayout />}>
          <Route path="/admin/users" element={<UsersPage />} />
          <Route path="/admin/settings" element={<SettingsPage />} />
          <Route path="/admin/programs" element={<ProgramsPage />} />
          <Route path="/admin/locations" element={<LocationsPage />} />
          <Route path="/admin/sla" element={<SlaPage />} />
          <Route path="/admin/keywords" element={<KeywordsPage />} />
        </Route>
      </Route>

      {/* --- 404 --- */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
