

// import React, { useState, useEffect } from 'react';
// import { User } from 'lucide-react';

// const ProfileData = () => {
//   const [profileData, setProfileData] = useState(null);
//   const [loading, setLoading] = useState(true);
//   const [error, setError] = useState(null);
//   const [profilePicture, setProfilePicture] = useState("/api/placeholder/40/40");
//   const [imageLoaded, setImageLoaded] = useState(false);
//   const [formData, setFormData] = useState({});
//   const [isSaving, setIsSaving] = useState(false);

//   useEffect(() => {
//     // Function to process image URL
//     const processImageUrl = (url) => {
//       if (url && url.includes('googleusercontent.com')) {
//         return url.split('=')[0] + '=s96-c-mo';
//       }
//       return url;
//     };

//     // Function to get user profile picture
//     const getUserPicture = () => {
//       const storedPicture = localStorage.getItem('user_picture');
//       console.log("Retrieved user picture:", storedPicture);
      
//       if (storedPicture && storedPicture !== "undefined" && storedPicture !== "null") {
//         const processedUrl = processImageUrl(storedPicture);
//         setProfilePicture(processedUrl);
//       } else {
//         setProfilePicture("/api/placeholder/40/40");
//       }
//     };

//     // Function to fetch profile data
//     const fetchProfileData = async () => {
//       try {
//         // Get token from localStorage
//         const token = localStorage.getItem('access');
//         const email = localStorage.getItem('user_email');
        
//         if (!token) {
//           throw new Error('Authentication token not found');
//         }

//         const response = await fetch('http://100.26.81.244/registration-status', {
//           headers: {
//             'Authorization': `Bearer ${token}`,
//             'Content-Type': 'application/json'
//           }
//         });

//         if (!response.ok) {
//           throw new Error(`Error: ${response.status}`);
//         }

//         const data = await response.json();
//         console.log("Profile data received:", data);
        
//         // If email exists in localStorage and not in data, add it
//         if (email && (!data.profile_data || !data.profile_data.email)) {
//           if (!data.profile_data) {
//             data.profile_data = {};
//           }
//           data.profile_data.email = email;
//         }
        
//         setProfileData(data);
//         setFormData(data.profile_data || {});
//         setLoading(false);
//       } catch (err) {
//         console.error("Error fetching profile data:", err);
//         setError(err.message);
//         setLoading(false);
//       }
//     };

//     // Execute both functions
//     getUserPicture();
//     fetchProfileData();
//   }, []);

//   // Handle form field changes
//   const handleInputChange = (e) => {
//     const { name, value } = e.target;
//     setFormData(prev => ({
//       ...prev,
//       [name]: value
//     }));
//   };

//   // Handle save changes
//   const handleSaveChanges = async () => {
//     try {
//       setIsSaving(true);
//       const token = localStorage.getItem('access');
//       if (!token) {
//         throw new Error('Authentication token not found');
//       }

//       // Update local state first
//       setProfileData(prev => ({
//         ...prev,
//         profile_data: formData
//       }));
      
//       // Log the save action
//       console.log("Saving all profile data:", formData);
    
//       await new Promise(resolve => setTimeout(resolve, 800));
      
      
//     } catch (err) {
//       console.error("Error saving profile data:", err);
//       alert("Failed to save changes. Please try again.");
//     } finally {
//       setIsSaving(false);
//     }
//   };

//   // Handle image loading errors
//   const handleImageError = () => {
//     setImageLoaded(false);
//     setProfilePicture("/api/placeholder/40/40");
//   };

//   if (loading) {
//     return <div className="flex justify-center items-center h-screen">Loading profile data...</div>;
//   }

//   if (error) {
//     return <div className="bg-red-100 p-4 rounded text-red-700 m-4">Error: {error}</div>;
//   }

//   const email = formData.email || localStorage.getItem('user_email') || "Not provided";

//   return (
//     <div className="w-full min-h-screen bg-white">
//       <div className="px-8 py-6 max-w-6xl mx-auto">
//         <div className="mb-8">
//           <h1 className="text-3xl text-center font-bold">User Profile</h1>
//         </div>
        
//         <div className="flex justify-center mb-10">
//           <div className="w-32 h-32 rounded-full overflow-hidden bg-green-700 flex items-center justify-center text-white text-5xl font-bold border-4 border-green-700">
//             {profilePicture !== "/api/placeholder/40/40" ? (
//               <img
//                 src={profilePicture}
//                 alt="Profile"
//                 className="w-full h-full object-cover"
//                 onError={handleImageError}
//                 onLoad={() => setImageLoaded(true)}
//                 referrerPolicy="no-referrer"
//                 crossOrigin="anonymous"
//               />
//             ) : (
//               email && email.charAt(0).toUpperCase()
//             )}
//           </div>
//         </div>

//         <div className="space-y-6">
//           <div className="mb-4">
//             <label className="block text-gray-700 mb-2">Investor Name:</label>
//             <input 
//               type="text" 
//               name="investor_name"
//               className="w-full p-2 border border-gray-300 rounded hover:border-blue-500 focus:border-blue-500 focus:outline-none" 
//               value={formData.investor_name || ""} 
//               onChange={handleInputChange}
//               placeholder="Enter your name"
//             />
//           </div>
          
//           <div className="mb-4">
//             <label className="block text-gray-700 mb-2">Email:</label>
//             <input 
//               type="text" 
//               name="email"
//               className="w-full p-2 border border-gray-300 rounded hover:border-blue-500 focus:border-blue-500 focus:outline-none" 
//               value={email} 
//               onChange={handleInputChange}
//               placeholder="Enter your email"
//             />
//           </div>
          
//           <div className="mb-4">
//             <label className="block text-gray-700 mb-2">Investor Type:</label>
//             <input 
//               type="text" 
//               name="investor_type"
//               className="w-full p-2 border border-gray-300 rounded hover:border-blue-500 focus:border-blue-500 focus:outline-none" 
//               value={formData.investor_type || ""} 
//               onChange={handleInputChange}
//               placeholder="E.g., Individual, Institutional, Angel"
//             />
//           </div>
          
//           <div className="mb-4">
//             <label className="block text-gray-700 mb-2">Investment Experience:</label>
//             <input 
//               type="text" 
//               name="investment_experience"
//               className="w-full p-2 border border-gray-300 rounded hover:border-blue-500 focus:border-blue-500 focus:outline-none" 
//               value={formData.investment_experience || ""} 
//               onChange={handleInputChange}
//               placeholder="E.g., 5 years, Beginner, Advanced"
//             />
//           </div>
          
//           <div className="mb-4">
//             <label className="block text-gray-700 mb-2">Background:</label>
//             <textarea 
//               name="background"
//               className="w-full p-2 border border-gray-300 rounded hover:border-blue-500 focus:border-blue-500 focus:outline-none h-24" 
//               value={formData.background || ""} 
//               onChange={handleInputChange}
//               placeholder="Tell us about your background"
//             />
//           </div>
          
//           <div className="mb-4">
//             <label className="block text-gray-700 mb-2">LinkedIn URL:</label>
//             <input 
//               type="text"
//               name="linkedin_url"
//               className="w-full p-2 border border-gray-300 rounded hover:border-blue-500 focus:border-blue-500 focus:outline-none" 
//               value={formData.linkedin_url || ""} 
//               onChange={handleInputChange}
//               placeholder="https://linkedin.com/in/yourprofile"
//             />
//           </div>
//           <div className="mt-6">
//             <button 
//               className={`bg-green-500 hover:bg-green-600 text-white font-medium py-2 px-4 rounded flex items-center justify-center ${isSaving ? 'opacity-75 cursor-not-allowed' : ''}`}
//               onClick={handleSaveChanges}
//               disabled={isSaving}
//             >
//               {isSaving ? 'Saving...' : 'Save Changes'}
//             </button>
//           </div>
//         </div>
//       </div>
//     </div>
//   );
// };

// export default ProfileData;


















import React, { useState, useEffect } from 'react';
import { User } from 'lucide-react';

const ProfileData = () => {
  const [profileData, setProfileData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [profilePicture, setProfilePicture] = useState("/api/placeholder/40/40");
  const [imageLoaded, setImageLoaded] = useState(false);
  const [formData, setFormData] = useState({});
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    // Function to process image URL
    const processImageUrl = (url) => {
      if (url && url.includes('googleusercontent.com')) {
        return url.split('=')[0] + '=s96-c-mo';
      }
      return url;
    };

    // Function to get user profile picture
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

    // Function to fetch profile data
    const fetchProfileData = async () => {
      try {
        // Get token from localStorage
        const token = localStorage.getItem('access');
        const email = localStorage.getItem('user_email');
        
        if (!token) {
          throw new Error('Authentication token not found');
        }

        const response = await fetch('http://100.26.81.244/registration-status', {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        });

        if (!response.ok) {
          throw new Error(`Error: ${response.status}`);
        }

        const data = await response.json();
        console.log("Profile data received:", data);
        
        // If email exists in localStorage and not in data, add it
        if (email && (!data.profile_data || !data.profile_data.email)) {
          if (!data.profile_data) {
            data.profile_data = {};
          }
          data.profile_data.email = email;
        }
        
        setProfileData(data);
        setFormData(data.profile_data || {});
        setLoading(false);
      } catch (err) {
        console.error("Error fetching profile data:", err);
        setError(err.message);
        setLoading(false);
      }
    };

    // Execute both functions
    getUserPicture();
    fetchProfileData();
  }, []);

  // Handle form field changes
  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  // Handle save changes
  const handleSaveChanges = async () => {
    try {
      setIsSaving(true);
      const token = localStorage.getItem('access');
      if (!token) {
        throw new Error('Authentication token not found');
      }

      // Prepare data for API call
      const dataToSend = {
        linkedin_url: formData.linkedin_url || "",
        investor_name: formData.investor_name || "",
        investor_type: formData.investor_type || "",
        investment_experience: formData.investment_experience || "",
        background: formData.background || ""
      };
      
      console.log("Saving profile data:", dataToSend);
      
      // Make API call to update profile
      const response = await fetch('http://100.26.81.244/complete-registration', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(dataToSend)
      });
      
      if (!response.ok) {
        throw new Error(`Error: ${response.status}`);
      }
      
      const result = await response.json();
      console.log("Profile update response:", result);
      
      // Update local state
      setProfileData(prev => ({
        ...prev,
        profile_data: formData
      }));
      
      alert("Profile updated successfully!");
      
    } catch (err) {
      console.error("Error saving profile data:", err);
      alert("Failed to save changes. Please try again.");
    } finally {
      setIsSaving(false);
    }
  };

  // Handle image loading errors
  const handleImageError = () => {
    setImageLoaded(false);
    setProfilePicture("/api/placeholder/40/40");
  };

  if (loading) {
    return <div className="flex justify-center items-center h-screen">Loading profile data...</div>;
  }

  if (error) {
    return <div className="bg-red-100 p-4 rounded text-red-700 m-4">Error: {error}</div>;
  }

  const email = formData.email || localStorage.getItem('user_email') || "Not provided";

  return (
    <div className="w-full min-h-screen bg-white">
      <div className="px-8 py-6 max-w-6xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl text-center font-bold">User Profile</h1>
        </div>
        
        <div className="flex justify-center mb-10">
          <div className="w-32 h-32 rounded-full overflow-hidden bg-green-700 flex items-center justify-center text-white text-5xl font-bold border-4 border-green-700">
            {profilePicture !== "/api/placeholder/40/40" ? (
              <img
                src={profilePicture}
                alt="Profile"
                className="w-full h-full object-cover"
                onError={handleImageError}
                onLoad={() => setImageLoaded(true)}
                referrerPolicy="no-referrer"
                crossOrigin="anonymous"
              />
            ) : (
              email && email.charAt(0).toUpperCase()
            )}
          </div>
        </div>

        <div className="space-y-6">
          <div className="mb-4">
            <label className="block text-gray-700 mb-2">Investor Name:</label>
            <input 
              type="text" 
              name="investor_name"
              className="w-full p-2 border border-gray-300 rounded hover:border-blue-500 focus:border-blue-500 focus:outline-none" 
              value={formData.investor_name || ""} 
              onChange={handleInputChange}
              placeholder="Enter your name"
            />
          </div>
          
          <div className="mb-4">
            <label className="block text-gray-700 mb-2">Email:</label>
            <input 
              type="text" 
              name="email"
              className="w-full p-2 border border-gray-300 rounded hover:border-blue-500 focus:border-blue-500 focus:outline-none" 
              value={email} 
              onChange={handleInputChange}
              placeholder="Enter your email"
            />
          </div>
          
          <div className="mb-4">
            <label className="block text-gray-700 mb-2">Investor Type:</label>
            <input 
              type="text" 
              name="investor_type"
              className="w-full p-2 border border-gray-300 rounded hover:border-blue-500 focus:border-blue-500 focus:outline-none" 
              value={formData.investor_type || ""} 
              onChange={handleInputChange}
              placeholder="E.g., Individual, Institutional, Angel"
            />
          </div>
          
          <div className="mb-4">
            <label className="block text-gray-700 mb-2">Investment Experience:</label>
            <input 
              type="text" 
              name="investment_experience"
              className="w-full p-2 border border-gray-300 rounded hover:border-blue-500 focus:border-blue-500 focus:outline-none" 
              value={formData.investment_experience || ""} 
              onChange={handleInputChange}
              placeholder="E.g., 5 years, Beginner, Advanced"
            />
          </div>
          
          <div className="mb-4">
            <label className="block text-gray-700 mb-2">Background:</label>
            <textarea 
              name="background"
              className="w-full p-2 border border-gray-300 rounded hover:border-blue-500 focus:border-blue-500 focus:outline-none h-24" 
              value={formData.background || ""} 
              onChange={handleInputChange}
              placeholder="Tell us about your background"
            />
          </div>
          
          <div className="mb-4">
            <label className="block text-gray-700 mb-2">LinkedIn URL:</label>
            <input 
              type="text"
              name="linkedin_url"
              className="w-full p-2 border border-gray-300 rounded hover:border-blue-500 focus:border-blue-500 focus:outline-none" 
              value={formData.linkedin_url || ""} 
              onChange={handleInputChange}
              placeholder="https://linkedin.com/in/yourprofile"
            />
          </div>
          <div className="mt-6">
            <button 
              className={`bg-green-500 hover:bg-green-600 text-white font-medium py-2 px-4 rounded flex items-center justify-center ${isSaving ? 'opacity-75 cursor-not-allowed' : ''}`}
              onClick={handleSaveChanges}
              disabled={isSaving}
            >
              {isSaving ? 'Saving...' : 'Save Changes'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProfileData;