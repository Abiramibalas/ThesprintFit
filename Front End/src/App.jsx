

import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import Login from "./components/Login";
import Layout from "./pages/Layout";
import Dashboard from "./dashboard/Dashboard";
import { GoogleOAuthProvider } from "@react-oauth/google";
import DataRoom from "./dataroom/DataRoom";
import ProfileData from "./pages/ProfileData";
import PortfolioFileData from "./portfolio/PortfolioFileData";

function App() {
  return (
    <GoogleOAuthProvider clientId="your-google-oauth-client-id">
      <Router>
        <Routes>
          <Route path="/" element={<Login />} />
          <Route path="/dashboard" element={<Layout />}>
            <Route index element={<Dashboard />} />
            <Route path="dataroom" element={<DataRoom />} />
            <Route path="userInfo" element={<ProfileData />} /> {/* Profile Data Route */}
            <Route path="investment" element={<PortfolioFileData />} />
          </Route>
        </Routes>
      </Router>
    </GoogleOAuthProvider>
  );
}

export default App;
