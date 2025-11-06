
// import React, { useState } from "react";
// import { useNavigate, useLocation } from "react-router-dom";
// import { FileSearch, Database, Briefcase, LogOut } from "lucide-react";
// import annularLogos from "../assets/sprintfit-logo.png";
// import ProfileData from "./ProfileData";  // Import the ProfileData component

// const Sidebar = () => {
//   const navigate = useNavigate();
//   const location = useLocation();

//   // State to toggle between sidebar and profile settings form
//   const [isProfileOpen, setIsProfileOpen] = useState(false);

//   const handleLogout = () => {
//     localStorage.clear();
//     navigate("/");
//   };

//   const handleProfileClick = () => {
//     // Navigate to profile settings page
//     navigate("/dashboard/userInfo");  // Updated path to match the route definition
//   };

//   return (
//     <div
//     className="w-64 min-h-screen bg-gray-800 text-white p-4 fixed left-0 top-0"
//     style={{
//       backgroundColor: '#2D2427',  // Corrected inline style syntax
//     }}
//   >
//       <div className="mb-8">
//         <img src={annularLogos} alt="TheSprintFit Logo" className="mb-4" />
//       </div>

//       {!isProfileOpen ? ( // Render sidebar content or profile form based on state
//         <nav className="space-y-4">
//           <button
//             onClick={() => navigate("/dashboard")}
//             className={`flex items-center space-x-2 w-full px-4 py-2 rounded-lg transition-colors ${
//               location.pathname === "/dashboard" ? "bg-[#171113]" : "text-gray-300 hover:bg-[#171113]"
//             }`}
//           >
//             <FileSearch size={20} />
//             <span>New Evaluation</span>
//           </button>

//           <button
//             onClick={() => navigate("/dashboard/dataroom")}
//             className={`flex items-center space-x-2 w-full px-4 py-2 rounded-lg transition-colors ${
//               location.pathname === "/dashboard/dataroom" ? "bg-[#171113]" :"text-gray-300 hover:bg-[#171113]"
//             }`}
//           >
//             <Database size={20} />
//             <span>Dataroom</span>
//           </button>

//           <button
//             onClick={() => navigate("/dashboard/investment")}
//             className={`flex items-center space-x-2 w-full px-4 py-2 rounded-lg transition-colors ${
//               location.pathname === "/investment" ? "bg-[#171113]" : "text-gray-300 hover:bg-[#171113]"
//             }`}
//           >
//             <Briefcase size={20} />
//             <span>Investment Portfolio</span>
//           </button>
//         </nav>
//       ) : (
//         <ProfileData /> // Render the ProfileData component when profile is open
//       )}

//       <div className="absolute bottom-4 left-4 right-4">
//         <button
//           onClick={handleLogout}
//           className="flex items-center space-x-2 ml-4 w-full px-4 py-2 text-gray-300 hover:bg-gray-700 rounded-lg transition-colors"
//         >
//           <LogOut size={20} />
//           <span>Logout</span>
//         </button>

//         <div className="mt-4 flex items-center ml-14 mb-8 space-x-2">
//   <img
//     src={localStorage.getItem('user_picture') || "/api/placeholder/40/40"}
//     alt="Profile"
//     className="w-10 h-10 rounded-full cursor-pointer"
//     onClick={handleProfileClick} // Navigate to the ProfileData page on click
//   />
// </div>
//       </div>
//     </div>
//   );
// };

// export default Sidebar;















import React, { useState, useEffect } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import { FileSearch, Database, Briefcase, LogOut, User } from "lucide-react";
import annularLogos from "../assets/sprintfit-logo.png";
import ProfileData from "./ProfileData";

const Sidebar = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [isProfileOpen, setIsProfileOpen] = useState(false);
  const [profilePicture, setProfilePicture] = useState("/api/placeholder/40/40");
  const [imageLoaded, setImageLoaded] = useState(false);

  // Load profile picture from localStorage on component mount
  useEffect(() => {
    // Function to sanitize and prepare the URL
    const processImageUrl = (url) => {
      // Check if it's a Google profile picture
      if (url && url.includes('googleusercontent.com')) {
        // Try using a proxy for Google images or set up image loading differently
        // Option 1: Remove any size parameters and add your own
        return url.split('=')[0] + '=s96-c-mo';
      }
      return url;
    };

    const getUserPicture = () => {
      const storedPicture = localStorage.getItem('user_picture');
      console.log("Retrieved user picture:", storedPicture);
      
      if (storedPicture && storedPicture !== "undefined" && storedPicture !== "null") {
        const processedUrl = processImageUrl(storedPicture);
        setProfilePicture(processedUrl);
      } else {
        setProfilePicture("/api/placeholder/40/40");
      }
    };

    getUserPicture();
    
    // Add event listener for storage changes
    window.addEventListener('storage', getUserPicture);
    
    return () => {
      window.removeEventListener('storage', getUserPicture);
    };
  }, []);

  const handleLogout = () => {
    localStorage.clear();
    navigate("/");
  };

  const handleProfileClick = () => {
    navigate("/dashboard/userInfo");
  };

  // Handle image loading errors
  const handleImageError = () => {
    console.log("Error loading image");
    setImageLoaded(false);
    // Try an alternative loading approach or use placeholder
    setProfilePicture("/api/placeholder/40/40");
  };

  return (
    <div
      className="w-64 min-h-screen bg-gray-800 text-white p-4 fixed left-0 top-0"
      style={{
        backgroundColor: '#2D2427',
      }}
    >
      <div className="mb-8">
        <img src={annularLogos} alt="TheSprintFit Logo" className="mb-4" />
      </div>

      {!isProfileOpen ? (
        <nav className="space-y-4">
          <button
            onClick={() => navigate("/dashboard")}
            className={`flex items-center space-x-2 w-full px-4 py-2 rounded-lg transition-colors ${
              location.pathname === "/dashboard" ? "bg-[#171113]" : "text-gray-300 hover:bg-[#171113]"
            }`}
          >
            <FileSearch size={20} />
            <span>New Evaluation</span>
          </button>

          <button
            onClick={() => navigate("/dashboard/dataroom")}
            className={`flex items-center space-x-2 w-full px-4 py-2 rounded-lg transition-colors ${
              location.pathname === "/dashboard/dataroom" ? "bg-[#171113]" : "text-gray-300 hover:bg-[#171113]"
            }`}
          >
            <Database size={20} />
            <span>Dataroom</span>
          </button>

          <button
            onClick={() => navigate("/dashboard/investment")}
            className={`flex items-center space-x-2 w-full px-4 py-2 rounded-lg transition-colors ${
              location.pathname === "/dashboard/investment" ? "bg-[#171113]" : "text-gray-300 hover:bg-[#171113]"
            }`}
          >
            <Briefcase size={20} />
            <span>Investment Portfolio</span>
          </button>
        </nav>
      ) : (
        <ProfileData />
      )}

      <div className="absolute bottom-4 left-4 right-4">
        <button
          onClick={handleLogout}
          className="flex items-center space-x-2 ml-4 w-full px-4 py-2 text-gray-300 hover:bg-gray-700 rounded-lg transition-colors"
        >
          <LogOut size={20} />
          <span>Logout</span>
        </button>

        <div className="mt-4 flex items-center ml-14 mb-8 space-x-2">
          {/* Two approaches for handling image loading - the first one will try to load the image */}
          {profilePicture !== "/api/placeholder/40/40" ? (
            <div className="w-10 h-10 rounded-full overflow-hidden border border-gray-400 flex items-center justify-center bg-gray-700 cursor-pointer" onClick={handleProfileClick}>
              <img
                src={profilePicture}
                alt="Profile"
                className="w-full h-full object-cover"
                onError={handleImageError}
                onLoad={() => setImageLoaded(true)}
                referrerPolicy="no-referrer"
                crossOrigin="anonymous"
              />
              {!imageLoaded && <User size={24} className="text-gray-300" />}
            </div>
          ) : (
            <div className="w-10 h-10 rounded-full border border-gray-400 flex items-center justify-center bg-gray-700 cursor-pointer" onClick={handleProfileClick}>
              <User size={24} className="text-gray-300" />
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Sidebar;