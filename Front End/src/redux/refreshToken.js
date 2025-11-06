

import axios from "axios";

// Create a separate instance for token refresh to avoid circular dependency
const refreshAxiosInstance = axios.create({
  baseURL: "http://100.26.81.244",
});

const refreshToken = async () => {
  try {
    const refresh_token = localStorage.getItem("refresh_token");
    
    if (!refresh_token) {
      throw new Error("No refresh token available");
    }
    
    const response = await refreshAxiosInstance.post("/refresh", {
      refresh_token: refresh_token,
    });
    
    if (response.data && response.data.access) {
      localStorage.setItem("access", response.data.access);
      return response.data.access;
    } else {
      throw new Error("Invalid response from refresh token endpoint");
    }
  } catch (error) {
    console.error("Error refreshing token:", error.message);
    throw error;
  }
};

export default refreshToken;