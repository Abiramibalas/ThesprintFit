
// import React, { useState, useRef, useEffect } from 'react';

// const RegistrationForm = ({ userData, accessToken, onRegister }) => {
//   const [formData, setFormData] = useState({
//     fullName: userData?.name || "",
//     email: userData?.email || "",
//     investor_name: "",
//     background: "",
//     linkedinURL: "",
//     investor_type: investorTypeTags.length > 0 ? investorTypeTags.join(', ') : '',
//     investment_experience: experienceTags.length > 0 ? experienceTags.join(', ') : '',
//   });

//   const [isSubmitting, setIsSubmitting] = useState(false);
//   const [isInvestorTypeOpen, setIsInvestorTypeOpen] = useState(false);
//   const [isExperienceOpen, setIsExperienceOpen] = useState(false);
//   const [investorTypeTags, setInvestorTypeTags] = useState([]);
//   const [experienceTags, setExperienceTags] = useState([]);
//   const [error, setError] = useState(null);

//   const investorTypes = ['Angel Investor', 'Venture Capital', 'Corporate Investor', 'Family Office', 'Seed Fund', 'Impact Investor'];
//   const experienceLevels = ['Early Stage', 'Growth Stage', 'Late Stage', 'All Stages'];

//   const investorTypeRef = useRef(null);
//   const experienceRef = useRef(null);

//   // Handle clicks outside the dropdown to close them
//   useEffect(() => {
//     const handleClickOutside = (event) => {
//       if (investorTypeRef.current && !investorTypeRef.current.contains(event.target)) {
//         setIsInvestorTypeOpen(false);
//       }
//       if (experienceRef.current && !experienceRef.current.contains(event.target)) {
//         setIsExperienceOpen(false);
//       }
//     };

//     document.addEventListener('mousedown', handleClickOutside);
//     return () => {
//       document.removeEventListener('mousedown', handleClickOutside);
//     };
//   }, []);

//   const handleChange = (e) => {
//     const { name, value } = e.target;
//     setFormData((prevState) => ({
//       ...prevState,
//       [name]: value,
//     }));
//   };

//   // Add this function to handle investor type selection
//   const handleInvestorTypeSelect = (type) => {
//     if (!investorTypeTags.includes(type)) {
//       setInvestorTypeTags([...investorTypeTags, type]);
//     }
//     setIsInvestorTypeOpen(false);
//   };

//   // Add this function to handle experience level selection
//   const handleExperienceSelect = (level) => {
//     if (!experienceTags.includes(level)) {
//       setExperienceTags([...experienceTags, level]);
//     }
//     setIsExperienceOpen(false);
//   };

//   const removeInvestorTag = (tag) => {
//     setInvestorTypeTags(investorTypeTags.filter((t) => t !== tag));
//   };

//   const addInvestorTag = (e) => {
//     if (e.key === 'Enter' && e.target.value.trim()) {
//       const newTag = e.target.value.trim();
//       if (!investorTypeTags.includes(newTag)) {
//         setInvestorTypeTags([...investorTypeTags, newTag]);
//       }
//       e.target.value = '';
//       e.preventDefault();
//     }
//   };

//   const removeExperienceTag = (tag) => {
//     setExperienceTags(experienceTags.filter((t) => t !== tag));
//   };

//   const addExperienceTag = (e) => {
//     if (e.key === 'Enter' && e.target.value.trim()) {
//       const newTag = e.target.value.trim();
//       if (!experienceTags.includes(newTag)) {
//         setExperienceTags([...experienceTags, newTag]);
//       }
//       e.target.value = '';
//       e.preventDefault();
//     }
//   };

//   const handleSubmit = async (e) => {
//     e.preventDefault();
//     setIsSubmitting(true);
//     setError(null);

//     // Include tags in the form data
//     const submitData = {
//       ...formData,
//       investorTypes: investorTypeTags,
//       experienceLevels: experienceTags
//     };

//     try {
//       await onRegister(submitData);
//     } catch (error) {
//       setError("Failed to register. Please try again.");
//       setIsSubmitting(false);
//     }
//   };

//   // X icon component for tag removal
//   const X = ({ size, className }) => (
//     <svg 
//       xmlns="http://www.w3.org/2000/svg" 
//       width={size} 
//       height={size} 
//       viewBox="0 0 24 24" 
//       fill="none" 
//       stroke="currentColor" 
//       strokeWidth="2" 
//       strokeLinecap="round" 
//       strokeLinejoin="round" 
//       className={className}
//     >
//       <line x1="18" y1="6" x2="6" y2="18"></line>
//       <line x1="6" y1="6" x2="18" y2="18"></line>
//     </svg>
//   );

//   return (
//     <div className="max-w-4xl mx-auto bg-white p-6 rounded-md">
//       <h2 className="text-sm font-bold text-gray-900 text-center">Create Account</h2>

//       {error && (
//         <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded relative">
//           <span className="block sm:inline">{error}</span>
//         </div>
//       )}

//       <form onSubmit={handleSubmit} className="space-y-4">
//         {/* Company Name */}
//         <div>
//           <label htmlFor="companyName" className="block text-sm font-medium text-gray-700">
//           investor Name *
//           </label>
//           <input
//             type="text"
//             id="companyName"
//             name="companyName"
//             value={formData.investor_name}
//             onChange={handleChange}
//             required
//             className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
//           />
//         </div>

//         <div className="bg-gray-50 rounded-xl p-4 sm:p-6 space-y-6">
//           <h3 className="text-lg font-semibold">Investor Type & Background</h3>

//           <div className="space-y-4">
//             <div className="relative" ref={investorTypeRef}>
//               <label className="block text-sm font-medium text-gray-700 mb-2">
//                 Investor Type
//               </label>
//               <div className="relative">
//                 <div className="w-full border border-gray-200 rounded-xl p-2 bg-white flex flex-wrap gap-2 min-h-[48px]">
//                   {investorTypeTags.map((tag, index) => (
//                     <div
//                       key={index}
//                       className="flex items-center gap-1 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
//                     >
//                       {tag}
//                       <button
//                         type="button"
//                         onClick={() => removeInvestorTag(tag)}
//                         className="hover:bg-gray-200 rounded-full p-0.5"
//                       >
//                         <X size={14} className="text-gray-500" />
//                       </button>
//                     </div>
//                   ))}
//                   <input
//                     type="text"
//                     placeholder={
//                       investorTypeTags.length === 0
//                         ? "Select or type investor type"
//                         : "Add more..."
//                     }
//                     className="flex-1 min-w-[120px] outline-none text-sm p-1"
//                     onKeyDown={addInvestorTag}
//                     onFocus={() => setIsInvestorTypeOpen(true)}
//                   />
//                 </div>

//                 {isInvestorTypeOpen && (
//                   <div className="absolute z-10 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg">
//                     <div className="max-h-48 overflow-y-auto">
//                       {investorTypes.map((type) => (
//                         <button
//                           key={type}
//                           className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 focus:bg-gray-100 focus:outline-none"
//                           onClick={(e) => {
//                             e.preventDefault();
//                             handleInvestorTypeSelect(type);
//                           }}
//                         >
//                           {type}
//                         </button>
//                       ))}
//                     </div>
//                   </div>
//                 )}
//               </div>
//             </div>

//             <div className="relative" ref={experienceRef}>
//               <label className="block text-sm font-medium text-gray-700 mb-2">
//                 Investment Experience
//               </label>
//               <div className="relative">
//                 <div className="w-full border border-gray-200 rounded-xl p-2 bg-white flex flex-wrap gap-2 min-h-[48px]">
//                   {experienceTags.map((tag, index) => (
//                     <div
//                       key={index}
//                       className="flex items-center gap-1 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
//                     >
//                       {tag}
//                       <button
//                         type="button"
//                         onClick={() => removeExperienceTag(tag)}
//                         className="hover:bg-gray-200 rounded-full p-0.5"
//                       >
//                         <X size={14} className="text-gray-500" />
//                       </button>
//                     </div>
//                   ))}
//                   <input
//                     type="text"
//                     placeholder={
//                       experienceTags.length === 0
//                         ? "Select or type experience level"
//                         : "Add more..."
//                     }
//                     className="flex-1 min-w-[120px] outline-none text-sm p-1"
//                     onKeyDown={addExperienceTag}
//                     onFocus={() => setIsExperienceOpen(true)}
//                   />
//                 </div>

//                 {isExperienceOpen && (
//                   <div className="absolute z-10 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg">
//                     <div className="max-h-48 overflow-y-auto">
//                       {experienceLevels.map((level) => (
//                         <button
//                           key={level}
//                           className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 focus:bg-gray-100 focus:outline-none"
//                           onClick={(e) => {
//                             e.preventDefault();
//                             handleExperienceSelect(level);
//                           }}
//                         >
//                           {level}
//                         </button>
//                       ))}
//                     </div>
//                   </div>
//                 )}
//               </div>
//             </div>
//           </div>
//         </div>

//         {/* Background */}
//         <div>
//           <label htmlFor="background" className="block text-sm font-medium text-gray-700">
//             Background *
//           </label>
//           <textarea
//             id="background"
//             name="background"
//             value={formData.background}
//             onChange={handleChange}
//             required
//             className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
//             rows="3"
//           />
//         </div>

//         {/* LinkedIn URL */}
//         <div>
//           <label htmlFor="linkedinURL" className="block text-sm font-medium text-gray-700">
//             LinkedIn URL *
//           </label>
//           <input
//             type="url"
//             id="linkedinURL"
//             name="linkedinURL"
//             value={formData.linkedinURL}
//             onChange={handleChange}
//             required
//             className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
//           />
//         </div>

//         {/* Submit Button */}
//         <div>
//           <button
//             type="submit"
//             disabled={isSubmitting}
//             className="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
//           >
//             {isSubmitting ? "Processing..." : "Register"}
//           </button>
//         </div>
//       </form>
//     </div>
//   );
// };

// export default RegistrationForm;
















import React, { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom'; // Add this import

const RegistrationForm = ({ userData, onRegister }) => {
  const navigate = useNavigate(); // Initialize the navigate function
  
  const [formData, setFormData] = useState({
    fullName: userData?.name || "",
    email: userData?.email || "",
    investor_name: "",
    background: "",
    linkedinURL: "",
    investor_type: "",
    investment_experience: "",
  });

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isInvestorTypeOpen, setIsInvestorTypeOpen] = useState(false);
  const [isExperienceOpen, setIsExperienceOpen] = useState(false);
  const [investorTypeTags, setInvestorTypeTags] = useState([]);
  const [experienceTags, setExperienceTags] = useState([]);
  const [error, setError] = useState(null);

  const investorTypes = ['Angel Investor', 'Venture Capital', 'Corporate Investor', 'Family Office', 'Seed Fund', 'Impact Investor'];
  const experienceLevels = ['Early Stage', 'Growth Stage', 'Late Stage', 'All Stages', 'Less than 1 year', '1-3 years', '3-5 years', '5+ years'];

  const investorTypeRef = useRef(null);
  const experienceRef = useRef(null);

  // Update formData when tags change
  useEffect(() => {
    setFormData(prev => ({
      ...prev,
      investor_type: investorTypeTags.join(', '),
      investment_experience: experienceTags.join(', ')
    }));
  }, [investorTypeTags, experienceTags]);

  // Handle clicks outside the dropdown to close them
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (investorTypeRef.current && !investorTypeRef.current.contains(event.target)) {
        setIsInvestorTypeOpen(false);
      }
      if (experienceRef.current && !experienceRef.current.contains(event.target)) {
        setIsExperienceOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, []);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prevState) => ({
      ...prevState,
      [name]: value,
    }));
  };

  // Handle investor type selection
  const handleInvestorTypeSelect = (type) => {
    if (!investorTypeTags.includes(type)) {
      setInvestorTypeTags([...investorTypeTags, type]);
    }
    setIsInvestorTypeOpen(false);
  };

  // Handle experience level selection
  const handleExperienceSelect = (level) => {
    if (!experienceTags.includes(level)) {
      setExperienceTags([...experienceTags, level]);
    }
    setIsExperienceOpen(false);
  };

  const removeInvestorTag = (tag) => {
    setInvestorTypeTags(investorTypeTags.filter((t) => t !== tag));
  };

  const addInvestorTag = (e) => {
    if (e.key === 'Enter' && e.target.value.trim()) {
      const newTag = e.target.value.trim();
      if (!investorTypeTags.includes(newTag)) {
        setInvestorTypeTags([...investorTypeTags, newTag]);
      }
      e.target.value = '';
      e.preventDefault();
    }
  };

  const removeExperienceTag = (tag) => {
    setExperienceTags(experienceTags.filter((t) => t !== tag));
  };

  const addExperienceTag = (e) => {
    if (e.key === 'Enter' && e.target.value.trim()) {
      const newTag = e.target.value.trim();
      if (!experienceTags.includes(newTag)) {
        setExperienceTags([...experienceTags, newTag]);
      }
      e.target.value = '';
      e.preventDefault();
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);
    setError(null);
    
    // Get token from local storage
    const token = localStorage.getItem('access');
    if (!token) {
      setError("Authentication token not found. Please login again.");
      setIsSubmitting(false);
      return;
    }
    
    // Prepare data for API request
    const apiData = {
      linkedin_url: formData.linkedinURL,
      investor_name: formData.investor_name,
      investor_type: formData.investor_type,
      investment_experience: formData.investment_experience,
      background: formData.background
    };
    
    try {
      const response = await fetch('http://100.26.81.244/complete-registration', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(apiData)
      });
      
      if (!response.ok) {
        throw new Error(`Registration failed with status: ${response.status}`);
      }
      
      const data = await response.json();
      
      // Store investor_name in localStorage
      localStorage.setItem('first_name', formData.investor_name);
      
      // Call onRegister with the response data
      if (onRegister) {
        onRegister(data);
      }
      
      // Navigate to dashboard after successful registration
      navigate('/dashboard');
    } catch (error) {
      console.error("Registration error:", error);
      setError("Failed to register. Please try again.");
    } finally {
      setIsSubmitting(false);
    }
  };


  // X icon component for tag removal
  const X = ({ size, className }) => (
    <svg 
      xmlns="http://www.w3.org/2000/svg" 
      width={size} 
      height={size} 
      viewBox="0 0 24 24" 
      fill="none" 
      stroke="currentColor" 
      strokeWidth="2" 
      strokeLinecap="round" 
      strokeLinejoin="round" 
      className={className}
    >
      <line x1="18" y1="6" x2="6" y2="18"></line>
      <line x1="6" y1="6" x2="18" y2="18"></line>
    </svg>
  );

  return (
    <div className="max-w-xl mx-auto bg-white p-8 rounded-md overflow-auto border border-white shadow-lg">
      <h1 className="text-xl font-bold text-gray-900 text-center mb-6">Create Investor Account</h1>

      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded relative mb-4">
          <span className="block sm:inline">{error}</span>
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">
        {/* Investor Name */}
        <div>
          <label htmlFor="investor_name" className="block text-sm font-medium text-gray-700">
            Investor Name *
          </label>
          <input
            type="text"
            id="investor_name"
            name="investor_name"
            value={formData.investor_name}
            onChange={handleChange}
            required
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          />
        </div>

        <div className="bg-gray-50 rounded-xl p-4 sm:p-6 space-y-6">
          <h3 className="text-lg font-semibold">Investor Type & Background</h3>

          <div className="space-y-4">
            <div className="relative" ref={investorTypeRef}>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Investor Type *
              </label>
              <div className="relative">
                <div className="w-full border border-gray-200 rounded-xl p-2 bg-white flex flex-wrap gap-2 min-h-[48px]">
                  {investorTypeTags.map((tag, index) => (
                    <div
                      key={index}
                      className="flex items-center gap-1 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
                    >
                      {tag}
                      <button
                        type="button"
                        onClick={() => removeInvestorTag(tag)}
                        className="hover:bg-gray-200 rounded-full p-0.5"
                      >
                        <X size={14} className="text-gray-500" />
                      </button>
                    </div>
                  ))}
                  <input
                    type="text"
                    placeholder={
                      investorTypeTags.length === 0
                        ? "Select or type investor type"
                        : "Add more..."
                    }
                    className="flex-1 min-w-[120px] outline-none text-sm p-1"
                    onKeyDown={addInvestorTag}
                    onFocus={() => setIsInvestorTypeOpen(true)}
                  />
                </div>

                {isInvestorTypeOpen && (
                  <div className="absolute z-10 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg">
                    <div className="max-h-48 overflow-y-auto">
                      {investorTypes.map((type) => (
                        <button
                          key={type}
                          className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 focus:bg-gray-100 focus:outline-none"
                          onClick={(e) => {
                            e.preventDefault();
                            handleInvestorTypeSelect(type);
                          }}
                        >
                          {type}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>

            <div className="relative" ref={experienceRef}>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Investment Experience *
              </label>
              <div className="relative">
                <div className="w-full border border-gray-200 rounded-xl p-2 bg-white flex flex-wrap gap-2 min-h-[48px]">
                  {experienceTags.map((tag, index) => (
                    <div
                      key={index}
                      className="flex items-center gap-1 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
                    >
                      {tag}
                      <button
                        type="button"
                        onClick={() => removeExperienceTag(tag)}
                        className="hover:bg-gray-200 rounded-full p-0.5"
                      >
                        <X size={14} className="text-gray-500" />
                      </button>
                    </div>
                  ))}
                  <input
                    type="text"
                    placeholder={
                      experienceTags.length === 0
                        ? "Select or type experience level"
                        : "Add more..."
                    }
                    className="flex-1 min-w-[120px] outline-none text-sm p-1"
                    onKeyDown={addExperienceTag}
                    onFocus={() => setIsExperienceOpen(true)}
                  />
                </div>

                {isExperienceOpen && (
                  <div className="absolute z-10 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg">
                    <div className="max-h-48 overflow-y-auto">
                      {experienceLevels.map((level) => (
                        <button
                          key={level}
                          className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 focus:bg-gray-100 focus:outline-none"
                          onClick={(e) => {
                            e.preventDefault();
                            handleExperienceSelect(level);
                          }}
                        >
                          {level}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Background */}
        <div>
          <label htmlFor="background" className="block text-sm font-medium text-gray-700">
            Background *
          </label>
          <textarea
            id="background"
            name="background"
            value={formData.background}
            onChange={handleChange}
            required
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
            rows="3"
            placeholder="Describe your investment background and experience"
          />
        </div>

        {/* LinkedIn URL */}
        <div>
          <label htmlFor="linkedinURL" className="block text-sm font-medium text-gray-700">
            LinkedIn URL *
          </label>
          <input
            type="url"
            id="linkedinURL"
            name="linkedinURL"
            value={formData.linkedinURL}
            onChange={handleChange}
            required
            placeholder="https://www.linkedin.com/in/your-profile"
            className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          />
        </div>

        {/* Submit Button */}
        <div>
          <button
            type="submit"
            disabled={isSubmitting}
            className="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isSubmitting ? "Processing..." : "Register"}
          </button>
        </div>
      </form>
    </div>
  );
};

export default RegistrationForm;