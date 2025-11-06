
import axios from "axios";
import refreshToken from "./refreshToken";

const privateAPI = axios.create({
  baseURL: "http://100.26.81.244",
});

// Request interceptor to attach JWT token
privateAPI.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("access");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for token refresh
privateAPI.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    
    // Check if error status is 401 (Unauthorized) and avoid retry loops
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      
      try {
        // Handle case where refresh token might be missing
        if (!localStorage.getItem("refresh_token")) {
          console.error("No refresh token available");
          localStorage.removeItem("access");
          return Promise.reject(new Error("No refresh token available"));
        }
        
        const newToken = await refreshToken();
        
        // Update the Authorization header with the new token
        originalRequest.headers.Authorization = `Bearer ${newToken}`;
        
        // Retry the original request
        return axios(originalRequest);
      } catch (refreshError) {
        // If refresh fails, redirect to login or handle as needed
        console.error("Token refresh failed:", refreshError.message);
        
        // Clear tokens
        localStorage.removeItem("access");
        localStorage.removeItem("refresh_token");
        
        
        return Promise.reject(refreshError);
      }
    }
    
    return Promise.reject(error);
  }
);

export default privateAPI;