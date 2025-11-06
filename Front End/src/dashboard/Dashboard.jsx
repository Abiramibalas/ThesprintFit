

// import React, { useState, useRef, useEffect } from 'react';
// import { Upload, X, Settings } from 'lucide-react';
// import AnalysisView from './AnalysisView';
// import privateAPI from '../redux/privateApi';
// import axios from 'axios';

// const Dashboard = () => {
  
//   const [investorTypeTags, setInvestorTypeTags] = useState([]);
//   const [experienceTags, setExperienceTags] = useState([]);
//   const [thesisTags, setThesisTags] = useState([]);
//   const [geographyTags, setGeographyTags] = useState([]);
//   const [stagesTags, setStagesTags] = useState([]);
//   const [businessModelTags, setBusinessModelTags] = useState([]);
//   const [techScalabilityTags, setTechScalabilityTags] = useState([]);
//   const [targetRoi, setTargetRoi] = useState(10);
//   const [exitHorizon, setExitHorizon] = useState(5);
//   const [checkSizeMin, setCheckSizeMin] = useState('');
//   const [checkSizeMax, setCheckSizeMax] = useState('');
//   const [preferredOwnership, setPreferredOwnership] = useState(10);
//   const [revenueType, setRevenueType] = useState('Monthly Recurring Revenue (MRR)');
//   const [revenueAmount, setRevenueAmount] = useState('');
//   const [currentView, setCurrentView] = useState('dashboard');
//   const [activeTab, setActiveTab] = useState('traction');
//   const [analysisData, setAnalysisData] = useState(null);
//   const [linkedinUrl, setLinkedinUrl] = useState('');
//   const [processingThesis, setProcessingThesis] = useState(false);
//   const [is_active, setIs_active] = useState(() => {
//     const savedIsActive = localStorage.getItem('is_active');
//     return savedIsActive ? JSON.parse(savedIsActive) : false;
//   }); 


//   // Dropdown states
//   const [isInvestorTypeOpen, setIsInvestorTypeOpen] = useState(false);
//   const [isExperienceOpen, setIsExperienceOpen] = useState(false);
//   const [isThesisDropdownOpen, setIsThesisDropdownOpen] = useState(false);
//   const [isGeographyDropdownOpen, setIsGeographyDropdownOpen] = useState(false);
//   const [isStagesOpen, setIsStagesOpen] = useState(false);
//   const [isBusinessModelOpen, setIsBusinessModelOpen] = useState(false);
//   const [isTechScalabilityOpen, setIsTechScalabilityOpen] = useState(false);
//   const [isRevenueDropdownOpen, setIsRevenueDropdownOpen] = useState(false);
  

//   // File upload states
//   const [selectedFile, setSelectedFile] = useState(null);
//   const [uploadProgress, setUploadProgress] = useState(0);
//   const [uploadError, setUploadError] = useState(null);
//   const [uploadSuccess, setUploadSuccess] = useState(false);
//   const [fileUrl, setFileUrl] = useState(null);

//   const [investorData, setInvestorData] = useState({
//     investor_type: "",
//     investment_experience: "Not specified",
//     investment_focus_areas: [],
//     primary_impact_areas: "Not specified",
//     geographical_preferences: [],
//     startup_stages: [],
//     business_models: [],
//     target_roi: "Not specified",
//     exit_horizon: "Not specified",
//     check_size_min: "Not specified",
//     check_size_max: "Not specified",
//     preferred_ownership: "Not specified",
//     revenue_milestones: "Not specified",
//     monthly_recurring_revenue: "Not specified",
//     tam: "Not specified",
//     sam: "Not specified",
//     som: "Not specified",
//     traction_revenue_market: "Not specified",
//     technology_scalability: []
//   });   
 

//         useEffect(() => {
//           const fetchInvestorDetails = async () => {
//             try {
//               const oldSubmissionId = localStorage.getItem('oldSubmissionId');
              
//               // Make the API request using the privateAPI instance
//               const response = await privateAPI.get(`/investors/${oldSubmissionId}`);
//               const data = response.data;
      
//               console.log("res of dash", data);
      
//               // Set investor type
//               setInvestorTypeTags(data.investor_type ? [data.investor_type] : []);
              
//         // Set investment experience
//         setExperienceTags(data.investment_experience ? [data.investment_experience] : []);

//         // Set investment focus areas and impact areas
//         setThesisTags(data.primary_impact_areas ? 
//           (Array.isArray(data.primary_impact_areas) ? data.primary_impact_areas : [data.primary_impact_areas]) : 
//           []
//         );

//         // Set geographical preferences
//         setGeographyTags(Array.isArray(data.geographical_preferences) ? 
//           data.geographical_preferences.filter(pref => pref !== "") : 
//           []
//         );

//         // Set startup stages
//         setStagesTags(Array.isArray(data.startup_stages) ? 
//           data.startup_stages.filter(stage => stage !== "") : 
//           []
//         );

//         // Set business models
//         setBusinessModelTags(Array.isArray(data.business_models) ? 
//           data.business_models.filter(model => model !== "") : 
//           []
//         );

//         // Set financial metrics
//         setTargetRoi(data.target_roi || 0);
//         setExitHorizon(data.exit_horizon || 0);

//         // Set technology & scalability
//         setTechScalabilityTags(Array.isArray(data.technology_scalability) ? 
//           data.technology_scalability.filter(tech => tech !== "") : 
//           []
//         );

//         // Set check sizes
//         setCheckSizeMin(data.check_size_min ? data.check_size_min.toString() : "0");
//         setCheckSizeMax(data.check_size_max ? data.check_size_max.toString() : "0");

//         // Set preferred ownership
//         setPreferredOwnership(data.preferred_ownership || 0);

//         // Set revenue information
//         if (data.revenue_milestones && data.revenue_milestones.includes("Monthly Recurring Revenue")) {
//           setRevenueType("Monthly Recurring Revenue (MRR)");
//           setRevenueAmount(data.monthly_recurring_revenue ? data.monthly_recurring_revenue.toString() : "0");
//         }

//         // Set market size metrics
//         setTomAmount(data.tam ? data.tam.toString() : "0");
//         setSomAmount(data.som ? data.som.toString() : "0");
//         setSamAmount(data.sam ? data.sam.toString() : "0");

//       } catch (error) {
//         console.error("Error fetching investor details:", error);
//       }
//     };

//     fetchInvestorDetails();
//   }, []);




  


  
//   // Form submission states
//   const [isSubmitting, setIsSubmitting] = useState(false);
//   const [submitError, setSubmitError] = useState(null);
//   const [submitSuccess, setSubmitSuccess] = useState(false);
//   const [showAnalysis, setShowAnalysis] = useState(false);

//   // Settings modal state
//   const [showSettings, setShowSettings] = useState(false);

//   const [settingsCompleted, setSettingsCompleted] = useState(false);

//   // Dropdown option arrays (from original code)
//   const investorTypes = ['Angel Investor', 'Venture Capital', 'Corporate Investor', 'Family Office', 'Seed Fund', 'Impact Investor'];
//   const experienceLevels = ['Early Stage', 'Growth Stage', 'Late Stage', 'All Stages'];
//   const thesisSuggestions = ['AI/ML', 'SaaS', 'Fintech', 'Healthtech', 'Cleantech', 'Edtech', 'Enterprise Software', 'Consumer Apps'];
//   const geographySuggestions = ['North America', 'Europe', 'Asia', 'Africa', 'South America', 'Global'];
//   const startupStages = ['Pre-revenue','Pre-seed', 'Seed', 'Series A', 'Series B', 'Series C+', 'Growth', 'Pre-IPO'];
//   const businessModels = ['SaaS', 'Marketplace', 'E-commerce', 'B2B', 'B2C', 'B2B2C', 'Hardware', 'Subscription'];
//   const technologyScalability = ['AI/ML', 'Blockchain', 'Cloud Infrastructure', 'Mobile-first', 'API-driven', 'IoT', 'AR/VR', 'Data Analytics'];
//   const revenueOptions = ['Monthly Recurring Revenue (MRR)', 'Annual Recurring Revenue (ARR)', 'Quarterly Revenue', 'Annual Revenue'];

//   // Ref for dropdown handling
//   const investorTypeRef = useRef(null);
//   const experienceRef = useRef(null);
//   const thesisRef = useRef(null);
//   const geographyRef = useRef(null);
//   const stagesRef = useRef(null);
//   const businessModelRef = useRef(null);
//   const techScalabilityRef = useRef(null);
//   const settingsModalRef = useRef(null);


//   // Market-specific states
//   const [tomAmount, setTomAmount] = useState('');
//   const [somAmount, setSomAmount] = useState('');
//   const [samAmount, setSamAmount] = useState('');

//   const handleTomChange = (e) => {
//     const value = e.target.value.replace(/[^\d.]/g, '');
//     setTomAmount(value);
//   };

//   const handleSomChange = (e) => {
//     const value = e.target.value.replace(/[^\d.]/g, '');
//     setSomAmount(value);
//   };

//   const handleSamChange = (e) => {
//     const value = e.target.value.replace(/[^\d.]/g, '');
//     setSamAmount(value);
//   };


//   useEffect(() => {
//     const handleClickOutside = (event) => {
//       if (investorTypeRef.current && !investorTypeRef.current.contains(event.target)) {
//         setIsInvestorTypeOpen(false);
//       }
//       if (experienceRef.current && !experienceRef.current.contains(event.target)) {
//         setIsExperienceOpen(false);
//       }
//       if (thesisRef.current && !thesisRef.current.contains(event.target)) {
//         setIsThesisDropdownOpen(false);
//       }
//       if (geographyRef.current && !geographyRef.current.contains(event.target)) {
//         setIsGeographyDropdownOpen(false);
//       }
//       if (stagesRef.current && !stagesRef.current.contains(event.target)) {
//         setIsStagesOpen(false);
//       }
//       if (businessModelRef.current && !businessModelRef.current.contains(event.target)) {
//         setIsBusinessModelOpen(false);
//       }
//       if (techScalabilityRef.current && !techScalabilityRef.current.contains(event.target)) {
//         setIsTechScalabilityOpen(false);
//       }
//     };
    
//     document.addEventListener('mousedown', handleClickOutside);
//     return () => {
//       document.removeEventListener('mousedown', handleClickOutside);
//     };
//   }, []);



//   // Dropdown handlers (simplified)
//   const handleInvestorTypeSelect = (type) => {
//     if (!investorTypeTags.includes(type)) {
//       setInvestorTypeTags([...investorTypeTags, type]);
//     }
//     setIsInvestorTypeOpen(false);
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

//   // Similar handlers for other dropdown fields
//   const handleExperienceSelect = (level) => {
//     if (!experienceTags.includes(level)) {
//       setExperienceTags([...experienceTags, level]);
//     }
//     setIsExperienceOpen(false);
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

//   // Handlers for other tag inputs would follow similar patterns
//   const handleThesisSelect = (thesis) => {
//     if (!thesisTags.includes(thesis)) {
//       setThesisTags([...thesisTags, thesis]);
//     }
//     setIsThesisDropdownOpen(false);
//   };

//   const removeThesisTag = (tag) => {
//     setThesisTags(thesisTags.filter((t) => t !== tag));
//   };

//   const addThesisTag = (e) => {
//     if (e.key === 'Enter' && e.target.value.trim()) {
//       const newTag = e.target.value.trim();
//       if (!thesisTags.includes(newTag)) {
//         setThesisTags([...thesisTags, newTag]);
//       }
//       e.target.value = '';
//       e.preventDefault();
//     }
//   };

//   const handleGeographySelect = (geography) => {
//     if (!geographyTags.includes(geography)) {
//       setGeographyTags([...geographyTags, geography]);
//     }
//     setIsGeographyDropdownOpen(false);
//   };

//   const removeGeographyTag = (tag) => {
//     setGeographyTags(geographyTags.filter((t) => t !== tag));
//   };

//   const addGeographyTag = (e) => {
//     if (e.key === 'Enter' && e.target.value.trim()) {
//       const newTag = e.target.value.trim();
//       if (!geographyTags.includes(newTag)) {
//         setGeographyTags([...geographyTags, newTag]);
//       }
//       e.target.value = '';
//       e.preventDefault();
//     }
//   };

//   const handleStageSelect = (stage) => {
//     if (!stagesTags.includes(stage)) {
//       setStagesTags([...stagesTags, stage]);
//     }
//     setIsStagesOpen(false);
//   };

//   const removeStageTag = (tag) => {
//     setStagesTags(stagesTags.filter((t) => t !== tag));
//   };

//   const addStageTag = (e) => {
//     if (e.key === 'Enter' && e.target.value.trim()) {
//       const newTag = e.target.value.trim();
//       if (!stagesTags.includes(newTag)) {
//         setStagesTags([...stagesTags, newTag]);
//       }
//       e.target.value = '';
//       e.preventDefault();
//     }
//   };

//   const handleBusinessModelSelect = (model) => {
//     if (!businessModelTags.includes(model)) {
//       setBusinessModelTags([...businessModelTags, model]);
//     }
//     setIsBusinessModelOpen(false);
//   };

//   const removeBusinessModelTag = (tag) => {
//     setBusinessModelTags(businessModelTags.filter((t) => t !== tag));
//   };

//   const addBusinessModelTag = (e) => {
//     if (e.key === 'Enter' && e.target.value.trim()) {
//       const newTag = e.target.value.trim();
//       if (!businessModelTags.includes(newTag)) {
//         setBusinessModelTags([...businessModelTags, newTag]);
//       }
//       e.target.value = '';
//       e.preventDefault();
//     }
//   };

//   const handleTechScalabilitySelect = (tech) => {
//     if (!techScalabilityTags.includes(tech)) {
//       setTechScalabilityTags([...techScalabilityTags, tech]);
//     }
//     setIsTechScalabilityOpen(false);
//   };

//   const removeTechScalabilityTag = (tag) => {
//     setTechScalabilityTags(techScalabilityTags.filter((t) => t !== tag));
//   };

//   const addTechScalabilityTag = (e) => {
//     if (e.key === 'Enter' && e.target.value.trim()) {
//       const newTag = e.target.value.trim();
//       if (!techScalabilityTags.includes(newTag)) {
//         setTechScalabilityTags([...techScalabilityTags, newTag]);
//       }
//       e.target.value = '';
//       e.preventDefault();
//     }
//   };


//   const handleFileUpload = async () => {
//     if (!selectedFile) {
//       // setUploadError('Please select a file to upload.');
//       return;
//     }
    
//     setIsSubmitting(true);
    
//     let currentSubmissionId = localStorage.getItem("currentSubmissionId");
//     let oldSubmissionId = localStorage.getItem("oldSubmissionId");
//     let isActive = JSON.parse(localStorage.getItem("is_active"));
    
//     // Determine which ID to use based on is_active flag
//     let submissionId = isActive ? currentSubmissionId : oldSubmissionId;
    
//     if (!submissionId) {
//       submissionId = await createSubmissionId();
//       if (!submissionId) {
//         setUploadError("Failed to generate submission ID. Please try again.");
//         setIsSubmitting(false);
//         return;
//       }
//       localStorage.setItem("currentSubmissionId", submissionId);
//     }
    
//     const formData = new FormData();
//     formData.append("file", selectedFile);
    
//     setUploadProgress(0);
//     let progress = 0;
//     const interval = setInterval(() => {
//       progress += 10;
//       if (progress <= 90) {
//         setUploadProgress(progress);
//       }
//     }, 300);
    
//     try {
//       const url = `/upload-pitch/?investor_id=${submissionId}`;
      
//       console.log("File upload URL:", url);
      
//       // Use Axios instead of fetch
//       const response = await privateAPI.post(url, formData, {
//         headers: { "Content-Type": "multipart/form-data" },
//         validateStatus: function (status) {
//           // Return true for all status codes to handle them manually
//           return true;
//         }
//       });
      
//       clearInterval(interval);
      
//       // Handle 422 error specifically
//       if (response.status === 422) {
//         setUploadProgress(0);
//         setIsSubmitting(false);
//         setUploadError("Please select a correct file.");
//         return;
//       }
      
//       // Handle other error status codes
//       if (response.status !== 200 && response.status !== 201) {
//         throw new Error(`Upload failed with status: ${response.status}`);
//       }
      
//       setUploadProgress(100);
      
//       const data = response.data;
//       setUploadSuccess(true);
//       setFileUrl(data.pitch_id);
      
//       if (data.pitch_id) {
//         localStorage.setItem("pitch_id", data.pitch_id);
//         console.log("Pitch ID stored in localStorage:", data.pitch_id);
//       }
      
//       if (data.s3_url) {
//         localStorage.setItem("s3_url", data.s3_url);
//         console.log("s3_url stored in localStorage:", data.s3_url);
//       }
      
//       const thesisFitPayload = {
//         pitch_deck_id: localStorage.getItem("pitch_id"),
//         investor_id: submissionId,
//         s3_url: localStorage.getItem("s3_url"),
//       };
      
//       console.log("Thesis fit payload:", thesisFitPayload);
      
//       setProcessingThesis(true);
      
//       // Use Axios for Compare Thesis Fit API
//       const thesisFitResponse = await privateAPI.post("/compare-thesis-fit/", thesisFitPayload, {
//         validateStatus: function (status) {
//           // Return true for all status codes to handle them manually
//           return true;
//         }
//       });
      
//       if (thesisFitResponse.status !== 200 && thesisFitResponse.status !== 201) {
//         throw new Error(`Thesis fit comparison failed with status: ${thesisFitResponse.status}`);
//       }
      
//       const thesisFitData = thesisFitResponse.data;
//       console.log("Thesis fit response:", thesisFitData);
      
//       if (thesisFitData.id) {
//         localStorage.setItem("id", thesisFitData.id);
//         console.log("Comparison ID stored in localStorage:", thesisFitData.id);
//       }
      
//       setProcessingThesis(false);
      
//       setAnalysisData({
//         thesisFitScore: 0,
//         keyInsight: "Analysis preparation complete. View detailed analysis for full insights.",
//         recommendation: "Proceed to detailed view for full investment recommendation.",
//       });
      
//       setIsSubmitting(false);
//     } catch (error) {
//       clearInterval(interval);
//       setUploadProgress(0);
//       setProcessingThesis(false);
//       setIsSubmitting(false);
//       setUploadError(error.message || "An unexpected error occurred. Please try again.");
//       console.error("Upload and analysis process error:", error);
//     }
//   };


// const handleRevenueChange = (e) => {
//     // Allow only numbers, commas, and decimals in the input
//     const value = e.target.value.replace(/[^0-9,.]/g, '');
//     setRevenueAmount(value);
//   };

//   const formatDisplayRevenue = (value) => {
//     if (!value) return '$0';
//     const numericValue = parseInt(value.replace(/,/g, ''), 10) || 0;
//     return `$${numericValue.toLocaleString()}`;
//   };

//   // File Upload handlers
//   const handleFileSelect = (e) => {
//     const file = e.target.files[0];
//     if (file) {
//       setSelectedFile(file);
//       setUploadError(null);
//       setUploadSuccess(false);
//       setUploadProgress(0);
      
//       // Check if we already have a submission ID
//       const submissionId = localStorage.getItem('currentSubmissionId');
      
//       // Auto-start upload only if we already have a submission ID
//       if (submissionId) {
//         setTimeout(() => {
//           handleFileUpload();
//         }, 500);
//       } else {
//         // Inform user they need to submit the form first
//         console.log('Please submit the form before uploading files.');
//       }
//     }
//   };


// const prepareFormData = () => {
//     // Parse the revenue amount to a valid number
//     let parsedRevenueAmount = 0;
    
//     try {
//       // Remove commas and non-numeric characters (except decimal point)
//       const cleanedAmount = revenueAmount ? revenueAmount.replace(/[^0-9.]/g, '') : '0';
//       parsedRevenueAmount = parseFloat(cleanedAmount) || 0;
//     } catch (error) {
//       console.error('Error parsing revenue amount:', error);
//       // Default to 0 if parsing fails
//       parsedRevenueAmount = 0;
//     }
    
//     // Ensure we have at least empty arrays or default values for all fields
//     const formData = {
//       investor_type: investorTypeTags.length > 0 ? investorTypeTags.join(', ') : '',
//       investment_experience: experienceTags.length > 0 ? experienceTags.join(', ') : '',
//       investment_focus_areas: thesisTags.length > 0 ? thesisTags : [''],
//       primary_impact_areas: thesisTags.length > 0 ? thesisTags.join(', ') : '',
//       geographical_preferences: geographyTags.length > 0 ? geographyTags : [''],
//       startup_stages: stagesTags.length > 0 ? stagesTags : [''],
//       business_models: businessModelTags.length > 0 ? businessModelTags : [''],
//       target_roi: parseFloat(targetRoi) || 5.5,
//       exit_horizon: parseInt(exitHorizon) || 5,
//       check_size_min: checkSizeMin ? parseInt(checkSizeMin.replace(/[^0-9]/g, '')) : 100000,
//       check_size_max: checkSizeMax ? parseInt(checkSizeMax.replace(/[^0-9]/g, '')) : 500000,
//       preferred_ownership: parseFloat(preferredOwnership) || 15.5,
//       revenue_milestones: `${revenueType}: ${revenueAmount || '0'}`,
//       monthly_recurring_revenue: parsedRevenueAmount,
//       tam: 1,
//       sam: 2, 
//       som: 3, 
//       traction_revenue_market: "Growing 15% MoM",
//       technology_scalability: techScalabilityTags.length > 0 ? techScalabilityTags : ['']
//     };
    
//     console.log('Prepared form data:', formData);
//     return formData;
//   };


//   const handleSubmit = async (e) => {
//     if (e) e.preventDefault();
//     setIsSubmitting(true);
//     setSubmitError(null);
//     setSubmitSuccess(false);
  
//     try {
//       const formData = prepareFormData();
  
//       console.log("Submitting form data:", formData); // Log the data being sent
  
//       const response = await privateAPI.post("/investors/", formData);
  
//       setSubmitSuccess(true);
//       console.log("Submission successful:", response.data);
  
//       // Store the submission ID in localStorage
//       localStorage.setItem("currentSubmissionId", response.data.investor_id);
  
//       if (showSettings) {
//         setShowSettings(false);
//       }
  
//       // Mark settings as completed
//       setSettingsCompleted(true);
  
//       // If there's a file selected, upload it using the stored ID
//       if (selectedFile) {
//         handleFileUpload();
//       }
  
//       // Toggle to the "Upload Pitch Deck" page after successful submission
//       setIs_active(false); // This will show the upload pitch deck section
//     } catch (error) {
//       setSubmitError(error.response?.data?.detail || "Submission failed");
//       console.error("Submission error:", error);
//     } finally {
//       setIsSubmitting(false);
//     }
//   };


//   const handleViewInvestorsClick = () => {
//     setIs_active(!is_active); // Toggle the is_active state
//   };


//   // Function to reset all form fields
//   const resetForm = () => {
//     setInvestorTypeTags([]);
//     setExperienceTags([]);
//     setThesisTags([]);
//     setGeographyTags([]);
//     setStagesTags([]);
//     setBusinessModelTags([]);
//     setTechScalabilityTags([]);
//     setTargetRoi(10);
//     setExitHorizon(5);
//     setCheckSizeMin('');
//     setCheckSizeMax('');
//     setPreferredOwnership(10);
//     setRevenueType('Monthly Recurring Revenue (MRR)');
//     setRevenueAmount('');
//     setTomAmount('');
//     setSomAmount('');
//     setSamAmount('');
//   };

//   // Handle Cancel button click
//   const handleCancel = () => {
//     resetForm(); // Reset all form fields
//     setSettingsCompleted(true); // Show "Upload your pitchdeck" section
//     setShowSettings(false); // Hide settings modal
//   };

//   // Handle Save Settings button click
//   const handleSaveSettings = (e) => {
//     e.preventDefault();
//     setSettingsCompleted(true); // Show "Upload your pitchdeck" section
//     setShowSettings(false); // Hide settings modal
//     // Form values are already preserved in state
//   };

//   // Handle Settings icon click
//   const handleSettingsClick = () => {
//     setSettingsCompleted(!settingsCompleted); // Toggle between settings form and upload section
//   };
  
//   // New function to handle starting the analysis
//   const handleStartAnalysis = () => {
//     if (uploadSuccess && fileUrl) {
//       setCurrentView('analysis');
//     } else if (!selectedFile) {
//       setUploadError('Please upload a pitch deck first.');
//     } else {
//       // If file selected but not yet successfully uploaded
//       handleFileUpload().then(() => {
//         if (uploadSuccess) {
//           setCurrentView('analysis');
//         }
//       });
//     }
//   };


//   const handleBackToDashboard = () => {
//     setCurrentView('dashboard');
//   };
  
//   if (currentView === 'analysis' && analysisData) {
//     return <AnalysisView data={analysisData} onBack={handleBackToDashboard} />;
//   }
 
  
//   return (
//     <div className="min-h-screen bg-gray-50 ml-24  mr-24">
//       {/* LinkedIn Form (if shown) */}
  
//       <div className="p-8">
//         <div className="flex justify-between items-center mb-8">
//           <div>
//             <h1 className="text-3xl font-semibold mb-2">
//               Hi Sprint Ventures, let's evaluate Startups!
//             </h1>
//             <p className="text-gray-600">
//               Your Startup Viability Assistant: Analyzing every angle of your
//               investment opportunity.
//             </p>
//           </div>
//           <button
//             className="p-2 bg-gray-100 rounded-full hover:bg-gray-200 transition-colors"
//             onClick={() => setIs_active(!is_active)} // Toggle between settings and upload
//           >
//             <span className="text-sm font-medium">
//               {is_active ? 'Upload Pitch Deck' : 'View Settings'}
//             </span>
//           </button>
//         </div>
  
//         {uploadSuccess && (
//           <div className="">
//             {/* File uploaded successfully!{" "} */}
//             <a href={fileUrl} target="_blank" rel="noopener noreferrer">
//               {/* View PDF */}
//             </a>
//           </div>
//         )}
  
//         {uploadError && (
//           <div className="mb-4 p-4 bg-red-100 text-red-700 rounded-lg">
//             Error uploading file: {uploadError}
//           </div>
//         )}
  
//         {showAnalysis && analysisData && <AnalysisView data={analysisData} />}
//       </div>
  
//       {is_active ? (
//       <div className="bg-white rounded-lg shadow-lg p-6">
//         <h2 className="text-2xl font-semibold mb-6">Settings</h2>
//           {/* Settings Form Content */}          
//           <form className="space-y-6">
//           <div className="bg-gray-50 rounded-xl p-6 space-y-6">
//   <h3 className="text-lg font-semibold">Investor Type & Background</h3>

//   <div className="space-y-4">
  
//     <div className="relative" ref={investorTypeRef}>
//       <label className="block text-sm font-medium text-gray-700 mb-2">
//         Investor Type
//       </label>
//       <div className="relative">
//         <div className="w-full border border-gray-200 rounded-xl p-2 bg-white flex flex-wrap gap-2 min-h-[48px]">
//           {investorTypeTags.map((tag, index) => (
//             <div
//               key={index}
//               className="flex items-center gap-1 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
//             >
//               {tag}
//               <button
//                 type="button"
//                 onClick={() => removeInvestorTag(tag)}
//                 className="hover:bg-gray-200 rounded-full p-0.5"
//               >
//                 <X size={14} className="text-gray-500" />
//               </button>
//             </div>
//           ))}
//           <input
//             type="text"
//             placeholder={
//               investorTypeTags.length === 0
//                 ? "Select or type investor type"
//                 : "Add more..."
//             }
//             className="flex-1 min-w-[120px] outline-none text-sm p-1"
//             onKeyDown={addInvestorTag}
//             onFocus={() => setIsInvestorTypeOpen(true)}
//             value={investorData.investor_type}
//           />
//         </div>

//         {isInvestorTypeOpen && (
//           <div className="absolute z-10 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg">
//             <div className="max-h-48 overflow-y-auto">
//               {investorTypes.map((type) => (
//                 <button
//                   key={type}
//                   className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 focus:bg-gray-100 focus:outline-none"
//                   onClick={(e) => {
//                     e.preventDefault();
//                     handleInvestorTypeSelect(type);
//                   }}
//                 >
//                   {type}
//                 </button>
//               ))}
//             </div>
//           </div>
//         )}
//       </div>
//     </div>

//     <div className="relative" ref={experienceRef}>
//       <label className="block text-sm font-medium text-gray-700 mb-2">
//         Investment Experience
//       </label>
//       <div className="relative">
//         <div className="w-full border border-gray-200 rounded-xl p-2 bg-white flex flex-wrap gap-2 min-h-[48px]">
//           {experienceTags.map((tag, index) => (
//             <div
//               key={index}
//               className="flex items-center gap-1 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
//             >
//               {tag}
//               <button
//                 type="button"
//                 onClick={() => removeExperienceTag(tag)}
//                 className="hover:bg-gray-200 rounded-full p-0.5"
//               >
//                 <X size={14} className="text-gray-500" />
//               </button>
//             </div>
//           ))}
//           <input
//             type="text"
//             placeholder={
//               experienceTags.length === 0
//                 ? "Select or type experience level"
//                 : "Add more..."
//             }
//             className="flex-1 min-w-[120px] outline-none text-sm p-1"
//             onKeyDown={addExperienceTag}
//             onFocus={() => setIsExperienceOpen(true)}
//           />
//         </div>

//         {isExperienceOpen && (
//           <div className="absolute z-10 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg">
//             <div className="max-h-48 overflow-y-auto">
//               {experienceLevels.map((level) => (
//                 <button
//                   key={level}
//                   className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 focus:bg-gray-100 focus:outline-none"
//                   onClick={(e) => {
//                     e.preventDefault();
//                     handleExperienceSelect(level);
//                   }}
//                 >
//                   {level}
//                 </button>
//               ))}
//             </div>
//           </div>
//         )}
//       </div>
//     </div>

//   </div>
// </div>

  
//             <div className="bg-gray-50 rounded-xl p-6 space-y-6">
//               <h3 className="text-lg font-semibold">Investment Focus Areas</h3>
  
//               <div className="space-y-4">
//                 {/* Investment Thesis */}
//                 <div className="relative" ref={thesisRef}>
//                   <label className="block text-sm font-medium text-gray-700 mb-2">
//                   Primary Impact Areas
//                   </label>
//                   <div className="relative">
//                     <div className="w-full border border-gray-200 rounded-xl p-2 bg-white flex flex-wrap gap-2 min-h-[48px]">
//                       {thesisTags.map((tag, index) => (
//                         <div
//                           key={index}
//                           className="flex items-center gap-1 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
//                         >
//                           {tag}
//                           <button
//                             type="button"
//                             onClick={() => removeThesisTag(tag)}
//                             className="hover:bg-gray-200 rounded-full p-0.5"
//                           >
//                             <X size={14} className="text-gray-500" />
//                           </button>
//                         </div>
//                       ))}
//                       <input
//                         type="text"
//                         placeholder={
//                           thesisTags.length === 0
//                             ? "Select or type investment areas"
//                             : "Add more..."
//                         }
//                         className="flex-1 min-w-[120px] outline-none text-sm p-1"
//                         onKeyDown={addThesisTag}
//                         onFocus={() => setIsThesisDropdownOpen(true)}
//                       />
//                     </div>
//                     {isThesisDropdownOpen && (
//                       <div className="absolute z-10 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg">
//                         <div className="max-h-48 overflow-y-auto">
//                           {thesisSuggestions.map((thesis) => (
//                             <button
//                               key={thesis}
//                               className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 focus:bg-gray-100 focus:outline-none"
//                               onClick={(e) => {
//                                 e.preventDefault();
//                                 handleThesisSelect(thesis);
//                               }}
//                             >
//                               {thesis}
//                             </button>
//                           ))}
//                         </div>
//                       </div>
//                     )}
//                   </div>
//                 </div>
  
//                 {/* Geographical Preferences */}
//                 <div className="relative" ref={geographyRef}>
//                   <label className="block text-sm font-medium text-gray-700 mb-2">
//                     Geographical Preferences
//                   </label>
//                   <div className="relative">
//                     <div className="w-full border border-gray-200 rounded-xl p-2 bg-white flex flex-wrap gap-2 min-h-[48px]">
//                       {geographyTags.map((tag, index) => (
//                         <div
//                           key={index}
//                           className="flex items-center gap-1 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
//                         >
//                           {tag}
//                           <button
//                             type="button"
//                             onClick={() => removeGeographyTag(tag)}
//                             className="hover:bg-gray-200 rounded-full p-0.5"
//                           >
//                             <X size={14} className="text-gray-500" />
//                           </button>
//                         </div>
//                       ))}
//                       <input
//                         type="text"
//                         placeholder={
//                           geographyTags.length === 0
//                             ? "Select or type regions"
//                             : "Add more..."
//                         }
//                         className="flex-1 min-w-[120px] outline-none text-sm p-1"
//                         onKeyDown={addGeographyTag}
//                         onFocus={() => setIsGeographyDropdownOpen(true)}
//                       />
//                     </div>
  
//                     {isGeographyDropdownOpen && (
//                       <div className="absolute z-10 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg">
//                         <div className="max-h-48 overflow-y-auto">
//                           {geographySuggestions.map((geography) => (
//                             <button
//                               key={geography}
//                               className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 focus:bg-gray-100 focus:outline-none"
//                               onClick={(e) => {
//                                 e.preventDefault();
//                                 handleGeographySelect(geography);
//                               }}
//                             >
//                               {geography}
//                             </button>
//                           ))}
//                         </div>
//                       </div>
//                     )}
//                   </div>
//                 </div>
  
//                 {/* Startup Stages */}
//                 <div className="relative" ref={stagesRef}>
//                   <label className="block text-sm font-medium text-gray-700 mb-2">
//                     Preferred Startup Stages
//                   </label>
//                   <div className="relative">
//                     <div className="w-full border border-gray-200 rounded-xl p-2 bg-white flex flex-wrap gap-2 min-h-[48px]">
//                       {stagesTags.map((tag, index) => (
//                         <div
//                           key={index}
//                           className="flex items-center gap-1 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
//                         >
//                           {tag}
//                           <button
//                             type="button"
//                             onClick={() => removeStageTag(tag)}
//                             className="hover:bg-gray-200 rounded-full p-0.5"
//                           >
//                             <X size={14} className="text-gray-500" />
//                           </button>
//                         </div>
//                       ))}
//                       <input
//                         type="text"
//                         placeholder={
//                           stagesTags.length === 0
//                             ? "Select or type preferred stages"
//                             : "Add more..."
//                         }
//                         className="flex-1 min-w-[120px] outline-none text-sm p-1"
//                         onKeyDown={addStageTag}
//                         onFocus={() => setIsStagesOpen(true)}
//                       />
//                     </div>
  
//                     {isStagesOpen && (
//                       <div className="absolute z-10 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg">
//                         <div className="max-h-48 overflow-y-auto">
//                           {startupStages.map((stage) => (
//                             <button
//                               key={stage}
//                               className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 focus:bg-gray-100 focus:outline-none"
//                               onClick={(e) => {
//                                 e.preventDefault();
//                                 handleStageSelect(stage);
//                               }}
//                             >
//                               {stage}
//                             </button>
//                           ))}
//                         </div>
//                       </div>
//                     )}
//                   </div>
//                 </div>
  
//                 {/* Business Model - MOVED FROM STARTUP CRITERIA */}
//                 <div className="relative" ref={businessModelRef}>
//                   <label className="block text-sm font-medium text-gray-700 mb-2">
//                     Preferred Business Models
//                   </label>
//                   <div className="relative">
//                     <div className="w-full border border-gray-200 rounded-xl p-2 bg-white flex flex-wrap gap-2 min-h-[48px]">
//                       {businessModelTags.map((tag, index) => (
//                         <div
//                           key={index}
//                           className="flex items-center gap-1 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
//                         >
//                           {tag}
//                           <button
//                             type="button"
//                             onClick={() => removeBusinessModelTag(tag)}
//                             className="hover:bg-gray-200 rounded-full p-0.5"
//                           >
//                             <X size={14} className="text-gray-500" />
//                           </button>
//                         </div>
//                       ))}
//                       <input
//                         type="text"
//                         placeholder={
//                           businessModelTags.length === 0
//                             ? "Select or type business models"
//                             : "Add more..."
//                         }
//                         className="flex-1 min-w-[120px] outline-none text-sm p-1"
//                         onKeyDown={addBusinessModelTag}
//                         onFocus={() => setIsBusinessModelOpen(true)}
//                       />
//                     </div>
  
//                     {isBusinessModelOpen && (
//                       <div className="absolute z-10 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg">
//                         <div className="max-h-48 overflow-y-auto">
//                           {businessModels.map((model) => (
//                             <button
//                               key={model}
//                               className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 focus:bg-gray-100 focus:outline-none"
//                               onClick={(e) => {
//                                 e.preventDefault();
//                                 handleBusinessModelSelect(model);
//                               }}
//                             >
//                               {model}
//                             </button>
//                           ))}
//                         </div>
//                       </div>
//                     )}
//                   </div>
//                 </div>
  
//                 {/* Financial Metrics - MOVED FROM STARTUP CRITERIA */}
//                 <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
//                   <div>
//                     <label className="block text-sm font-medium text-gray-700 mb-2">
//                       Target ROI (%)
//                     </label>
//                     <input
//                       type="range"
//                       min="1"
//                       max="100"
//                       value={targetRoi}
//                       onChange={(e) => setTargetRoi(parseInt(e.target.value, 10))}
//                       className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
//                     />
//                     <div className="flex justify-between mt-1 text-xs text-gray-500">
//                       <span>1%</span>
//                       <span>{targetRoi}%</span>
//                       <span>100%</span>
//                     </div>
//                   </div>
  
//                   <div>
//                     <label className="block text-sm font-medium text-gray-700 mb-2">
//                       Exit Horizon (Years)
//                     </label>
//                     <input
//                       type="range"
//                       min="1"
//                       max="10"
//                       value={exitHorizon}
//                       onChange={(e) =>
//                         setExitHorizon(parseInt(e.target.value, 10))
//                       }
//                       className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
//                     />
//                     <div className="flex justify-between mt-1 text-xs text-gray-500">
//                       <span>1 yr</span>
//                       <span>{exitHorizon} yrs</span>
//                       <span>10 yrs</span>
//                     </div>
//                   </div>
//                 </div>
//               </div>
//             </div>
  
//             <div className="bg-gray-50 rounded-xl p-6 space-y-6">
//               <h3 className="text-lg font-semibold">Startup Criteria</h3>
  
//               <div className="space-y-4">
//                 {/* Technology & Scalability */}
//                 <div className="relative" ref={techScalabilityRef}>
//                   <label className="block text-sm font-medium text-gray-700 mb-2">
//                     Technology & Scalability Focus
//                   </label>
//                   <div className="relative">
//                     <div className="w-full border border-gray-200 rounded-xl p-2 bg-white flex flex-wrap gap-2 min-h-[48px]">
//                       {techScalabilityTags.map((tag, index) => (
//                         <div
//                           key={index}
//                           className="flex items-center gap-1 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
//                         >
//                           {tag}
//                           <button
//                             type="button"
//                             onClick={() => removeTechScalabilityTag(tag)}
//                             className="hover:bg-gray-200 rounded-full p-0.5"
//                           >
//                             <X size={14} className="text-gray-500" />
//                           </button>
//                         </div>
//                       ))}
//                       <input
//                         type="text"
//                         placeholder={
//                           techScalabilityTags.length === 0
//                             ? "Select or type technology focus"
//                             : "Add more..."
//                         }
//                         className="flex-1 min-w-[120px] outline-none text-sm p-1"
//                         onKeyDown={addTechScalabilityTag}
//                         onFocus={() => setIsTechScalabilityOpen(true)}
//                       />
//                     </div>
  
//                     {isTechScalabilityOpen && (
//                       <div className="absolute z-10 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg">
//                         <div className="max-h-48 overflow-y-auto">
//                           {technologyScalability.map((tech) => (
//                             <button
//                               key={tech}
//                               className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 focus:bg-gray-100 focus:outline-none"
//                               onClick={(e) => {
//                                 e.preventDefault();
//                                 handleTechScalabilitySelect(tech);
//                               }}
//                             >
//                               {tech}
//                             </button>
//                           ))}
//                         </div>
//                       </div>
//                     )}
//                   </div>
//                 </div>
  
//                 <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
//                   <div>
//                     <label className="block text-sm font-medium text-gray-700 mb-2">
//                       Check Size (Min)
//                     </label>
//                     <div className="relative">
//                       <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
//                         <span className="text-gray-500 sm:text-sm">$</span>
//                       </div>
//                       <input
//                         type="text"
//                         value={checkSizeMin}
//                         onChange={(e) =>
//                           setCheckSizeMin(e.target.value.replace(/[^0-9,]/g, ""))
//                         }
//                         className="block w-full pl-7 pr-12 py-2 border border-gray-200 rounded-lg focus:ring-blue-500 focus:border-blue-500"
//                         placeholder="0"
//                       />
//                     </div>
//                   </div>
  
//                   <div>
//                     <label className="block text-sm font-medium text-gray-700 mb-2">
//                       Check Size (Max)
//                     </label>
//                     <div className="relative">
//                       <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
//                         <span className="text-gray-500 sm:text-sm">$</span>
//                       </div>
//                       <input
//                         type="text"
//                         value={checkSizeMax}
//                         onChange={(e) =>
//                           setCheckSizeMax(e.target.value.replace(/[^0-9,]/g, ""))
//                         }
//                         className="block w-full pl-7 pr-12 py-2 border border-gray-200 rounded-lg focus:ring-blue-500 focus:border-blue-500"
//                         placeholder="0"
//                       />
//                     </div>
//                   </div>
//                 </div>
  
//                 <div>
//                   <label className="block text-sm font-medium text-gray-700 mb-2">
//                     Preferred Ownership (%)
//                   </label>
//                   <input
//                     type="range"
//                     min="1"
//                     max="50"
//                     value={preferredOwnership}
//                     onChange={(e) =>
//                       setPreferredOwnership(parseInt(e.target.value, 10))
//                     }
//                     className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
//                   />
//                   <div className="flex justify-between mt-1 text-xs text-gray-500">
//                     <span>1%</span>
//                     <span>{preferredOwnership}%</span>
//                     <span>50%</span>
//                   </div>
//                 </div>
  

//                 {/* strat data */} 

//                 {/* Revenue Inputs */}
//                 <div>
//                   <label className="block text-sm font-medium text-gray-700 mb-2">
//                     Minimum Revenue Requirements
//                   </label>
  
//                   <div className="mb-4">
//                     <div className="flex items-center border border-gray-200 rounded-lg overflow-hidden">
//                       <div
//                         className={`flex-1 p-3 text-center font-medium cursor-pointer ${
//                           activeTab === "Traction" ? "bg-white" : "bg-gray-100"
//                         }`}
//                         onClick={() => setActiveTab("Traction")}
//                       >
//                         Traction
//                       </div>
//                       <div
//                         className={`flex-1 p-3 text-center font-medium cursor-pointer ${
//                           activeTab === "Revenue" ? "bg-white" : "bg-gray-100"
//                         }`}
//                         onClick={() => setActiveTab("Revenue")}
//                       >
//                         Revenue
//                       </div>
//                       <div
//                         className={`flex-1 p-3 text-center font-medium cursor-pointer ${
//                           activeTab === "Market" ? "bg-white" : "bg-gray-100"
//                         }`}
//                         onClick={() => setActiveTab("Market")}
//                       >
//                         Market
//                       </div>
//                     </div>
//                   </div>
  
//                   {activeTab === "Revenue" && (
//                     <>
//                       <div className="mb-2">
//                         <h3 className="text-sm font-medium mb-2">
//                           Revenue Milestones
//                         </h3>
//                       </div>
  
//                       <div className="mb-4">
//                         <div className="relative">
//                           <select
//                             value={revenueType}
//                             onChange={(e) => setRevenueType(e.target.value)}
//                             className="w-full border border-gray-200 rounded-lg px-4 py-2 bg-white text-left appearance-none pr-10"
//                           >
//                             {revenueOptions.map((option) => (
//                               <option key={option} value={option}>
//                                 {option}
//                               </option>
//                             ))}
//                           </select>
//                           <div className="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none">
//                             <svg
//                               className="w-5 h-5 text-gray-400"
//                               viewBox="0 0 20 20"
//                               fill="currentColor"
//                             >
//                               <path
//                                 fillRule="evenodd"
//                                 d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z"
//                                 clipRule="evenodd"
//                               />
//                             </svg>
//                           </div>
//                         </div>
//                       </div>
  
//                       <div>
//                         <div className="mb-2">
//                           <p className="text-sm">
//                             Revenue: ${revenueAmount || "0"}
//                           </p>
//                         </div>
//                         <input
//                           type="text"
//                           value={revenueAmount}
//                           onChange={handleRevenueChange}
//                           className="w-full border border-gray-200 rounded-lg px-4 py-2 focus:ring-blue-500 focus:border-blue-500"
//                           placeholder="Enter amount"
//                         />
//                       </div>
//                     </>
//                   )}
  
//                   {activeTab === "Market" && (
//                     <>
//                       <div className="mb-2">
//                         <h3 className="text-sm font-medium mb-2">
//                           Market Size Metrics
//                         </h3>
//                       </div>
  
//                       <div className="space-y-4">
//                         <div>
//                           <div className="mb-2">
//                             <p className="text-sm">
//                               Total Obtainable Market (TOM): ${tomAmount || "0"}
//                             </p>
//                           </div>
//                           <input
//                             type="text"
//                             value={tomAmount}
//                             onChange={handleTomChange}
//                             className="w-full border border-gray-200 rounded-lg px-4 py-2 focus:ring-blue-500 focus:border-blue-500"
//                             placeholder="Enter TOM amount"
//                           />
//                         </div>
  
//                         <div>
//                           <div className="mb-2">
//                             <p className="text-sm">
//                               Serviceable Obtainable Market (SOM): $
//                               {somAmount || "0"}
//                             </p>
//                           </div>
//                           <input
//                             type="text"
//                             value={somAmount}
//                             onChange={handleSomChange}
//                             className="w-full border border-gray-200 rounded-lg px-4 py-2 focus:ring-blue-500 focus:border-blue-500"
//                             placeholder="Enter SOM amount"
//                           />
//                         </div>
  
//                         <div>
//                           <div className="mb-2">
//                             <p className="text-sm">
//                               Serviceable Available Market (SAM): $
//                               {samAmount || "0"}
//                             </p>
//                           </div>
//                           <input
//                             type="text"
//                             value={samAmount}
//                             onChange={handleSamChange}
//                             className="w-full border border-gray-200 rounded-lg px-4 py-2 focus:ring-blue-500 focus:border-blue-500"
//                             placeholder="Enter SAM amount"
//                           />
//                         </div>
//                       </div>
//                     </>
//                   )}
  
//                   {activeTab === "Traction" && (
//                     <div className="mb-2">
//                       <h3 className="text-sm font-medium mb-2">
//                         Traction Metrics
//                       </h3>
//                       <p className="text-sm text-gray-500">
//                         Traction input fields would go here
//                       </p>
//                     </div>
//                   )}
//                 </div>  
                
//                 {/* end data */}
                
//               </div>
//             </div>
  
//             <div className="flex justify-end space-x-3">
//               <button
//                 type="button"
//                 onClick={handleCancel}
//                 className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50"
//               >
//                 Cancel
//               </button>
//               <button
//                 type="button"
//                 onClick={handleSubmit}
//                 className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
//               >
//                 Save
//               </button>
//             </div>
//           </form>
//         </div>
//       ) : (
//         <div className="bg-white rounded-lg shadow-sm p-6">
//           <div className="w-full mx-auto">
//             <form onSubmit={(e) => e.preventDefault()}>
//               <div className="mb-6">
//                 <h3 className="text-lg font-medium mb-4">
//                   Upload your pitchdeck:
//                 </h3>
//                 <div className="flex flex-col space-y-4">
//                   <div className="flex items-center space-x-4">
//                     <label className="flex items-center px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors cursor-pointer">
//                       <Upload className="w-4 h-4 mr-2" />
//                       Choose PDF
//                       <input
//                         type="file"
//                         accept=".pdf"
//                         className="hidden"
//                         onChange={handleFileSelect}
//                       />
//                     </label>
//                     {selectedFile && (
//                       <span className="text-sm text-gray-600">
//                         Selected: {selectedFile.name}
//                       </span>
//                     )}
//                   </div>
  
//                   {uploadProgress > 0 && (
//                     <div className="w-full bg-gray-200 rounded-full h-2">
//                       <div
//                         className="bg-blue-500 h-2 rounded-full transition-all duration-300"
//                         style={{ width: `${uploadProgress}%` }}
//                       />
//                     </div>
//                   )}
  
//                   {uploadSuccess && fileUrl && (
//                     <div className="p-3 bg-green-50 text-green-700 rounded-lg flex items-center justify-between">
//                       <span>
//                         <strong>Success!</strong> Pitch deck uploaded
//                         successfully.
//                       </span>
//                       <a
//                         href={fileUrl}
//                         target="_blank"
//                         rel="noopener noreferrer"
//                         className="text-blue-600 hover:underline"
//                       >
//                         View PDF
//                       </a>
//                     </div>
//                   )}
  
//                   {uploadError && (
//                     <div className="p-3 bg-red-50 text-red-700 rounded-lg">
//                       Error: {uploadError}
//                     </div>
//                   )}
  
//                   <p className="text-sm text-gray-500">
//                     Maximum file size: 50MB. Accepted format: PDF only.
//                   </p>
//                 </div>
//               </div>
  
//               <button
//       type="button"
//       disabled={isSubmitting || (!uploadSuccess && !selectedFile)}
//       className={`w-full text-white py-3 px-4 rounded-lg ${
//         uploadSuccess && !isSubmitting
//           ? "bg-blue-600 hover:bg-teal-700 text-white"
//           : "bg-blue-300 text-blue-600"
//       } disabled:opacity-50 transition-colors`}
//       onClick={handleStartAnalysis}
//     >
//       {isSubmitting
//         ? "Processing..."
//         : uploadSuccess
//         ? "View Full Analysis"
//         : "Start Analysis"}
//     </button>
//             </form>
//           </div>
//         </div>
//       )}
//     </div>
//   );  
// };

// export default Dashboard;


















import React, { useState, useRef, useEffect } from 'react';
import { Upload, X, Settings } from 'lucide-react';
import AnalysisView from './AnalysisView';
import privateAPI from '../redux/privateApi';
import axios from 'axios';

const Dashboard = () => {
  
  const [investorTypeTags, setInvestorTypeTags] = useState([]);
  const [experienceTags, setExperienceTags] = useState([]);
  const [thesisTags, setThesisTags] = useState([]);
  const [geographyTags, setGeographyTags] = useState([]);
  const [stagesTags, setStagesTags] = useState([]);
  const [businessModelTags, setBusinessModelTags] = useState([]);
  const [techScalabilityTags, setTechScalabilityTags] = useState([]);
  const [targetRoi, setTargetRoi] = useState(10);
  const [exitHorizon, setExitHorizon] = useState(5);
  const [checkSizeMin, setCheckSizeMin] = useState('');
  const [checkSizeMax, setCheckSizeMax] = useState('');
  const [preferredOwnership, setPreferredOwnership] = useState(10);
  const [revenueType, setRevenueType] = useState('Monthly Recurring Revenue (MRR)');
  const [revenueAmount, setRevenueAmount] = useState('');
  const [currentView, setCurrentView] = useState('dashboard');
  const [activeTab, setActiveTab] = useState('traction');
  const [analysisData, setAnalysisData] = useState(null);
  const [linkedinUrl, setLinkedinUrl] = useState('');
  const [processingThesis, setProcessingThesis] = useState(false);
  const [is_active, setIs_active] = useState(() => {
    const savedIsActive = localStorage.getItem('is_active');
    return savedIsActive ? JSON.parse(savedIsActive) : false;
  }); 

  const [viewMode, setViewMode] = useState("upload");
  const [showThesisSettings, setShowThesisSettings] = useState(false);
  // Dropdown states
  const [isInvestorTypeOpen, setIsInvestorTypeOpen] = useState(false);
  const [isExperienceOpen, setIsExperienceOpen] = useState(false);
  const [isFormOpen, setIsFormOpen] = useState(true); 

  //-------------


  const [isThesisDropdownOpen, setIsThesisDropdownOpen] = useState(false);
  const [isGeographyDropdownOpen, setIsGeographyDropdownOpen] = useState(false);
  const [isStagesOpen, setIsStagesOpen] = useState(false);
  const [isBusinessModelOpen, setIsBusinessModelOpen] = useState(false);
  const [isTechScalabilityOpen, setIsTechScalabilityOpen] = useState(false);
  const [isRevenueDropdownOpen, setIsRevenueDropdownOpen] = useState(false);
  

  // File upload states
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploadError, setUploadError] = useState(null);
  const [uploadSuccess, setUploadSuccess] = useState(false);
  const [fileUrl, setFileUrl] = useState(null);

  const [investorData, setInvestorData] = useState({
    investor_type: "",
    investment_experience: "Not specified",
    investment_focus_areas: [],
    primary_impact_areas: "Not specified",
    geographical_preferences: [],
    startup_stages: [],
    business_models: [],
    target_roi: "Not specified",
    exit_horizon: "Not specified",
    check_size_min: "Not specified",
    check_size_max: "Not specified",
    preferred_ownership: "Not specified",
    revenue_milestones: "Not specified",
    monthly_recurring_revenue: "Not specified",
    tam: "Not specified",
    sam: "Not specified",
    som: "Not specified",
    traction_revenue_market: "Not specified",
    technology_scalability: []
  });   
 

        useEffect(() => {
          const fetchInvestorDetails = async () => {
            try {
              const oldSubmissionId = localStorage.getItem('oldSubmissionId');
              
              // Make the API request using the privateAPI instance
              const response = await privateAPI.get(`/investors/${oldSubmissionId}`);
              const data = response.data;
      
              console.log("res of dash", data);
      
              // Set investor type
              setInvestorTypeTags(data.investor_type ? [data.investor_type] : []);
              
        // Set investment experience
        setExperienceTags(data.investment_experience ? [data.investment_experience] : []);

        // Set investment focus areas and impact areas
        setThesisTags(data.primary_impact_areas ? 
          (Array.isArray(data.primary_impact_areas) ? data.primary_impact_areas : [data.primary_impact_areas]) : 
          []
        );

        // Set geographical preferences
        setGeographyTags(Array.isArray(data.geographical_preferences) ? 
          data.geographical_preferences.filter(pref => pref !== "") : 
          []
        );

        // Set startup stages
        setStagesTags(Array.isArray(data.startup_stages) ? 
          data.startup_stages.filter(stage => stage !== "") : 
          []
        );

        // Set business models
        setBusinessModelTags(Array.isArray(data.business_models) ? 
          data.business_models.filter(model => model !== "") : 
          []
        );

        // Set financial metrics
        setTargetRoi(data.target_roi || 0);
        setExitHorizon(data.exit_horizon || 0);

        // Set technology & scalability
        setTechScalabilityTags(Array.isArray(data.technology_scalability) ? 
          data.technology_scalability.filter(tech => tech !== "") : 
          []
        );

        // Set check sizes
        setCheckSizeMin(data.check_size_min ? data.check_size_min.toString() : "0");
        setCheckSizeMax(data.check_size_max ? data.check_size_max.toString() : "0");

        // Set preferred ownership
        setPreferredOwnership(data.preferred_ownership || 0);

        // Set revenue information
        if (data.revenue_milestones && data.revenue_milestones.includes("Monthly Recurring Revenue")) {
          setRevenueType("Monthly Recurring Revenue (MRR)");
          setRevenueAmount(data.monthly_recurring_revenue ? data.monthly_recurring_revenue.toString() : "0");
        }

        // Set market size metrics
        setTomAmount(data.tam ? data.tam.toString() : "0");
        setSomAmount(data.som ? data.som.toString() : "0");
        setSamAmount(data.sam ? data.sam.toString() : "0");

      } catch (error) {
        console.error("Error fetching investor details:", error);
      }
    };

    fetchInvestorDetails();
  }, []);




  


  
  // Form submission states
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState(null);
  const [submitSuccess, setSubmitSuccess] = useState(false);
  const [showAnalysis, setShowAnalysis] = useState(false);

  // Settings modal state
  const [showSettings, setShowSettings] = useState(false);

  const [settingsCompleted, setSettingsCompleted] = useState(false);

  // Dropdown option arrays (from original code)
  const investorTypes = ['Angel Investor', 'Venture Capital', 'Corporate Investor', 'Family Office', 'Seed Fund', 'Impact Investor'];
  const experienceLevels = ['Early Stage', 'Growth Stage', 'Late Stage', 'All Stages'];
  const thesisSuggestions = ['AI/ML', 'SaaS', 'Fintech', 'Healthtech', 'Cleantech', 'Edtech', 'Enterprise Software', 'Consumer Apps'];
  const geographySuggestions = ['North America', 'Europe', 'Asia', 'Africa', 'South America', 'Global'];
  const startupStages = ['Pre-revenue','Pre-seed', 'Seed', 'Series A', 'Series B', 'Series C+', 'Growth', 'Pre-IPO'];
  const businessModels = ['SaaS', 'Marketplace', 'E-commerce', 'B2B', 'B2C', 'B2B2C', 'Hardware', 'Subscription'];
  const technologyScalability = ['AI/ML', 'Blockchain', 'Cloud Infrastructure', 'Mobile-first', 'API-driven', 'IoT', 'AR/VR', 'Data Analytics'];
  const revenueOptions = ['Monthly Recurring Revenue (MRR)', 'Annual Recurring Revenue (ARR)', 'Quarterly Revenue', 'Annual Revenue'];

  // Ref for dropdown handling
  const investorTypeRef = useRef(null);
  const experienceRef = useRef(null);
  const thesisRef = useRef(null);
  const geographyRef = useRef(null);
  const stagesRef = useRef(null);
  const businessModelRef = useRef(null);
  const techScalabilityRef = useRef(null);
  const settingsModalRef = useRef(null);


  // Market-specific states
  const [tomAmount, setTomAmount] = useState('');
  const [somAmount, setSomAmount] = useState('');
  const [samAmount, setSamAmount] = useState('');

  const handleTomChange = (e) => {
    const value = e.target.value.replace(/[^\d.]/g, '');
    setTomAmount(value);
  };

  const handleSomChange = (e) => {
    const value = e.target.value.replace(/[^\d.]/g, '');
    setSomAmount(value);
  };

  const handleSamChange = (e) => {
    const value = e.target.value.replace(/[^\d.]/g, '');
    setSamAmount(value);
  };


  useEffect(() => {
    const handleClickOutside = (event) => {
      if (investorTypeRef.current && !investorTypeRef.current.contains(event.target)) {
        setIsInvestorTypeOpen(false);
      }
      if (experienceRef.current && !experienceRef.current.contains(event.target)) {
        setIsExperienceOpen(false);
      }
      if (thesisRef.current && !thesisRef.current.contains(event.target)) {
        setIsThesisDropdownOpen(false);
      }
      if (geographyRef.current && !geographyRef.current.contains(event.target)) {
        setIsGeographyDropdownOpen(false);
      }
      if (stagesRef.current && !stagesRef.current.contains(event.target)) {
        setIsStagesOpen(false);
      }
      if (businessModelRef.current && !businessModelRef.current.contains(event.target)) {
        setIsBusinessModelOpen(false);
      }
      if (techScalabilityRef.current && !techScalabilityRef.current.contains(event.target)) {
        setIsTechScalabilityOpen(false);
      }
    };
    
    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, []);



  // Dropdown handlers (simplified)
  const handleInvestorTypeSelect = (type) => {
    if (!investorTypeTags.includes(type)) {
      setInvestorTypeTags([...investorTypeTags, type]);
    }
    setIsInvestorTypeOpen(false);
  };


  // const handleThesisSettingsClick = () => {
  //   setShowThesisSettings(true);
  //   setViewMode("settings");
  // };


  const handleThesisSettingsClick = () => {
    const isActive = localStorage.getItem('is_active') === 'true';
    if (!isActive) {
      setShowThesisSettings(true);
    }
  };


  //-----------
  const removeInvestorTag = (tag) => {
    setInvestorTypeTags(investorTypeTags.filter((t) => t !== tag));
  };
//-----------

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
//----------------------------------





  // Similar handlers for other dropdown fields
  const handleExperienceSelect = (level) => {
    if (!experienceTags.includes(level)) {
      setExperienceTags([...experienceTags, level]);
    }
    setIsExperienceOpen(false);
  };


  //-----------
  const removeExperienceTag = (tag) => {
    setExperienceTags(experienceTags.filter((t) => t !== tag));
  };
  //--------------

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

  //----------------------------------------

  useEffect(() => {
    const isActive = localStorage.getItem('is_active') === 'true';
    setShowThesisSettings(isActive);
  }, []);

  // Click handler for thesis settings text
  // const handleThesisSettingsClick = () => {
  //   const isActive = localStorage.getItem('is_active') === 'true';
  //   if (!isActive) {
  //     setShowThesisSettings(true);
  //   }
  // };



  // Handlers for other tag inputs would follow similar patterns
  const handleThesisSelect = (thesis) => {
    if (!thesisTags.includes(thesis)) {
      setThesisTags([...thesisTags, thesis]);
    }
    setIsThesisDropdownOpen(false);
  };

  const removeThesisTag = (tag) => {
    setThesisTags(thesisTags.filter((t) => t !== tag));
  };

  const addThesisTag = (e) => {
    if (e.key === 'Enter' && e.target.value.trim()) {
      const newTag = e.target.value.trim();
      if (!thesisTags.includes(newTag)) {
        setThesisTags([...thesisTags, newTag]);
      }
      e.target.value = '';
      e.preventDefault();
    }
  };

  const handleGeographySelect = (geography) => {
    if (!geographyTags.includes(geography)) {
      setGeographyTags([...geographyTags, geography]);
    }
    setIsGeographyDropdownOpen(false);
  };

  const removeGeographyTag = (tag) => {
    setGeographyTags(geographyTags.filter((t) => t !== tag));
  };

  const addGeographyTag = (e) => {
    if (e.key === 'Enter' && e.target.value.trim()) {
      const newTag = e.target.value.trim();
      if (!geographyTags.includes(newTag)) {
        setGeographyTags([...geographyTags, newTag]);
      }
      e.target.value = '';
      e.preventDefault();
    }
  };

  const handleStageSelect = (stage) => {
    if (!stagesTags.includes(stage)) {
      setStagesTags([...stagesTags, stage]);
    }
    setIsStagesOpen(false);
  };

  const removeStageTag = (tag) => {
    setStagesTags(stagesTags.filter((t) => t !== tag));
  };

  const addStageTag = (e) => {
    if (e.key === 'Enter' && e.target.value.trim()) {
      const newTag = e.target.value.trim();
      if (!stagesTags.includes(newTag)) {
        setStagesTags([...stagesTags, newTag]);
      }
      e.target.value = '';
      e.preventDefault();
    }
  };

  const handleBusinessModelSelect = (model) => {
    if (!businessModelTags.includes(model)) {
      setBusinessModelTags([...businessModelTags, model]);
    }
    setIsBusinessModelOpen(false);
  };

  const removeBusinessModelTag = (tag) => {
    setBusinessModelTags(businessModelTags.filter((t) => t !== tag));
  };

  const addBusinessModelTag = (e) => {
    if (e.key === 'Enter' && e.target.value.trim()) {
      const newTag = e.target.value.trim();
      if (!businessModelTags.includes(newTag)) {
        setBusinessModelTags([...businessModelTags, newTag]);
      }
      e.target.value = '';
      e.preventDefault();
    }
  };

  const handleTechScalabilitySelect = (tech) => {
    if (!techScalabilityTags.includes(tech)) {
      setTechScalabilityTags([...techScalabilityTags, tech]);
    }
    setIsTechScalabilityOpen(false);
  };

  const removeTechScalabilityTag = (tag) => {
    setTechScalabilityTags(techScalabilityTags.filter((t) => t !== tag));
  };

  const addTechScalabilityTag = (e) => {
    if (e.key === 'Enter' && e.target.value.trim()) {
      const newTag = e.target.value.trim();
      if (!techScalabilityTags.includes(newTag)) {
        setTechScalabilityTags([...techScalabilityTags, newTag]);
      }
      e.target.value = '';
      e.preventDefault();
    }
  };


  const handleFileUpload = async () => {
    if (!selectedFile) {
      // setUploadError('Please select a file to upload.');
      return;
    }
    
    setIsSubmitting(true);
    
    let currentSubmissionId = localStorage.getItem("currentSubmissionId");
    let oldSubmissionId = localStorage.getItem("oldSubmissionId");
    let isActive = JSON.parse(localStorage.getItem("is_active"));
    
    // Determine which ID to use based on is_active flag
    let submissionId = isActive ? currentSubmissionId : oldSubmissionId;
    
    if (!submissionId) {
      submissionId = await createSubmissionId();
      if (!submissionId) {
        setUploadError("Failed to generate submission ID. Please try again.");
        setIsSubmitting(false);
        return;
      }
      localStorage.setItem("currentSubmissionId", submissionId);
    }
    
    const formData = new FormData();
    formData.append("file", selectedFile);
    
    setUploadProgress(0);
    let progress = 0;
    const interval = setInterval(() => {
      progress += 10;
      if (progress <= 90) {
        setUploadProgress(progress);
      }
    }, 300);
    
    try {
      const url = `/upload-pitch/?investor_id=${submissionId}`;
      
      console.log("File upload URL:", url);
      
      // Use Axios instead of fetch
      const response = await privateAPI.post(url, formData, {
        headers: { "Content-Type": "multipart/form-data" },
        validateStatus: function (status) {
          // Return true for all status codes to handle them manually
          return true;
        }
      });
      
      clearInterval(interval);
      
      // Handle 422 error specifically
      if (response.status === 422) {
        setUploadProgress(0);
        setIsSubmitting(false);
        setUploadError("Please select a correct file.");
        return;
      }
      
      // Handle other error status codes
      if (response.status !== 200 && response.status !== 201) {
        throw new Error(`Upload failed with status: ${response.status}`);
      }
      
      setUploadProgress(100);
      
      const data = response.data;
      setUploadSuccess(true);
      setFileUrl(data.pitch_id);
      
      if (data.pitch_id) {
        localStorage.setItem("pitch_id", data.pitch_id);
        console.log("Pitch ID stored in localStorage:", data.pitch_id);
      }
      
      if (data.s3_url) {
        localStorage.setItem("s3_url", data.s3_url);
        console.log("s3_url stored in localStorage:", data.s3_url);
      }
      
      const thesisFitPayload = {
        pitch_deck_id: localStorage.getItem("pitch_id"),
        investor_id: submissionId,
        s3_url: localStorage.getItem("s3_url"),
      };
      
      console.log("Thesis fit payload:", thesisFitPayload);
      
      setProcessingThesis(true);
      
      // Use Axios for Compare Thesis Fit API
      const thesisFitResponse = await privateAPI.post("/compare-thesis-fit/", thesisFitPayload, {
        validateStatus: function (status) {
          // Return true for all status codes to handle them manually
          return true;
        }
      });
      
      if (thesisFitResponse.status !== 200 && thesisFitResponse.status !== 201) {
        throw new Error(`Thesis fit comparison failed with status: ${thesisFitResponse.status}`);
      }
      
      const thesisFitData = thesisFitResponse.data;
      console.log("Thesis fit response:", thesisFitData);
      
      if (thesisFitData.id) {
        localStorage.setItem("id", thesisFitData.id);
        console.log("Comparison ID stored in localStorage:", thesisFitData.id);
      }
      
      setProcessingThesis(false);
      
      setAnalysisData({
        thesisFitScore: 0,
        keyInsight: "Analysis preparation complete. View detailed analysis for full insights.",
        recommendation: "Proceed to detailed view for full investment recommendation.",
      });
      
      setIsSubmitting(false);
    } catch (error) {
      clearInterval(interval);
      setUploadProgress(0);
      setProcessingThesis(false);
      setIsSubmitting(false);
      setUploadError(error.message || "An unexpected error occurred. Please try again.");
      console.error("Upload and analysis process error:", error);
    }
  };


const handleRevenueChange = (e) => {
    // Allow only numbers, commas, and decimals in the input
    const value = e.target.value.replace(/[^0-9,.]/g, '');
    setRevenueAmount(value);
  };

  const formatDisplayRevenue = (value) => {
    if (!value) return '$0';
    const numericValue = parseInt(value.replace(/,/g, ''), 10) || 0;
    return `$${numericValue.toLocaleString()}`;
  };

  // File Upload handlers
  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedFile(file);
      setUploadError(null);
      setUploadSuccess(false);
      setUploadProgress(0);
      
      // Check if we already have a submission ID
      const submissionId = localStorage.getItem('currentSubmissionId');
      
      // Auto-start upload only if we already have a submission ID
      if (submissionId) {
        setTimeout(() => {
          handleFileUpload();
        }, 500);
      } else {
        // Inform user they need to submit the form first
        console.log('Please submit the form before uploading files.');
      }
    }
  };





  ///-------------main code please do not miss it ------------------------

// const prepareFormData = () => {
//     // Parse the revenue amount to a valid number
//     let parsedRevenueAmount = 0;
    
//     try {
//       // Remove commas and non-numeric characters (except decimal point)
//       const cleanedAmount = revenueAmount ? revenueAmount.replace(/[^0-9.]/g, '') : '0';
//       parsedRevenueAmount = parseFloat(cleanedAmount) || 0;
//     } catch (error) {
//       console.error('Error parsing revenue amount:', error);
//       // Default to 0 if parsing fails
//       parsedRevenueAmount = 0;
//     }
    
//     // Ensure we have at least empty arrays or default values for all fields
//     const formData = {
//       investor_type: investorTypeTags.length > 0 ? investorTypeTags.join(', ') : '',
//       investment_experience: experienceTags.length > 0 ? experienceTags.join(', ') : '',
//       investment_focus_areas: thesisTags.length > 0 ? thesisTags : [''],
//       primary_impact_areas: thesisTags.length > 0 ? thesisTags.join(', ') : '',
//       geographical_preferences: geographyTags.length > 0 ? geographyTags : [''],
//       startup_stages: stagesTags.length > 0 ? stagesTags : [''],
//       business_models: businessModelTags.length > 0 ? businessModelTags : [''],
//       target_roi: parseFloat(targetRoi) || 5.5,
//       exit_horizon: parseInt(exitHorizon) || 5,
//       check_size_min: checkSizeMin ? parseInt(checkSizeMin.replace(/[^0-9]/g, '')) : 100000,
//       check_size_max: checkSizeMax ? parseInt(checkSizeMax.replace(/[^0-9]/g, '')) : 500000,
//       preferred_ownership: parseFloat(preferredOwnership) || 15.5,
//       revenue_milestones: `${revenueType}: ${revenueAmount || '0'}`,
//       monthly_recurring_revenue: parsedRevenueAmount,
//       tam: 1,
//       sam: 2, 
//       som: 3, 
//       traction_revenue_market: "Growing 15% MoM",
//       technology_scalability: techScalabilityTags.length > 0 ? techScalabilityTags : ['']
//     };
    
//     console.log('Prepared form data:', formData);
//     return formData;
//   };

  // const handleSubmit = async (e) => {
  //   if (e) e.preventDefault();
  //   setIsSubmitting(true);
  //   setSubmitError(null);
  //   setSubmitSuccess(false);
    
  //   try {
  //     const formData = prepareFormData();
      
  //     console.log("Submitting form data:", formData); // Log the data being sent
      
  //     const response = await privateAPI.post("/investors/", formData);
      
  //     setSubmitSuccess(true);
  //     console.log("Submission successful:", response.data);
      
  //     // Store the submission ID in localStorage
  //     localStorage.setItem("currentSubmissionId", response.data.investor_id);
      
  //     if (showSettings) {
  //       setShowThesisSettings(false); // This will close the form
  //     }
      
  //     // Mark settings as completed
  //     setSettingsCompleted(true);
      
  //     // If there's a file selected, upload it using the stored ID
  //     if (selectedFile) {
  //       handleFileUpload();
  //     }
      
  //     // Toggle to the "Upload Pitch Deck" page after successful submission
  //     setIs_active(false); // This will show the upload pitch deck section
  //   } catch (error) {
  //     setSubmitError(error.response?.data?.detail || "Submission failed");
  //     console.error("Submission error:", error);
  //   } finally {
  //     setIsSubmitting(false);
  //   }
  // };
  ///--------------------------------------

///-------------------



const prepareFormData = () => {
  // Parse the revenue amount to a valid number
  let parsedRevenueAmount = 0;
  
  try {
    // Remove commas and non-numeric characters (except decimal point)
    const cleanedAmount = revenueAmount ? revenueAmount.replace(/[^0-9.]/g, '') : '0';
    parsedRevenueAmount = parseFloat(cleanedAmount) || 0;
  } catch (error) {
    console.error('Error parsing revenue amount:', error);
    // Default to 0 if parsing fails
    parsedRevenueAmount = 0;
  }
  
  const original_id = localStorage.getItem("original_id");


  // Ensure we have at least empty arrays or default values for all fields
  const formData = {
    investor_id: original_id, // Include original_id in the form data
    investor_type: investorTypeTags.length > 0 ? investorTypeTags.join(', ') : '',
    investment_experience: experienceTags.length > 0 ? experienceTags.join(', ') : '',
    investment_focus_areas: thesisTags.length > 0 ? thesisTags : [''],
    primary_impact_areas: thesisTags.length > 0 ? thesisTags.join(', ') : '',
    geographical_preferences: geographyTags.length > 0 ? geographyTags : [''],
    startup_stages: stagesTags.length > 0 ? stagesTags : [''],
    business_models: businessModelTags.length > 0 ? businessModelTags : [''],
    target_roi: parseFloat(targetRoi) || 5.5,
    exit_horizon: parseInt(exitHorizon) || 5,
    check_size_min: checkSizeMin ? parseInt(checkSizeMin.replace(/[^0-9]/g, '')) : 100000,
    check_size_max: checkSizeMax ? parseInt(checkSizeMax.replace(/[^0-9]/g, '')) : 500000,
    preferred_ownership: parseFloat(preferredOwnership) || 15.5,
    revenue_milestones: `${revenueType}: ${revenueAmount || '0'}`,
    monthly_recurring_revenue: parsedRevenueAmount,
    tam: 1,
    sam: 2,
    som: 3,
    traction_revenue_market: "Growing 15% MoM",
    technology_scalability: techScalabilityTags.length > 0 ? techScalabilityTags : ['']
  };
  
  console.log('Prepared form data:', formData);
  return formData;
};


const handleSubmit = async (e) => {
  if (e) e.preventDefault();
  setIsSubmitting(true);
  setSubmitError(null);
  setSubmitSuccess(false);
  
  try {
    const formData = prepareFormData();
    
    console.log("Submitting form data:", formData); // Log the data being sent
    
    const response = await privateAPI.post("/investors/", formData);
    
    setSubmitSuccess(true);
    console.log("Submission successful:", response.data);
    
    // Store the new investor_id from the response in localStorage
    if (response.data && response.data.investor_id) {
      localStorage.setItem("currentSubmissionId", response.data.investor_id);
    }

 //-------    

    if (formData.investor_id) {
      localStorage.setItem("investor_id", formData.investor_id);
    }

//-------
    
    if (showSettings) {
      setShowThesisSettings(false); // This will close the form
    }
    
    // Mark settings as completed
    setSettingsCompleted(true);
    
    // If there's a file selected, upload it using the stored ID
    if (selectedFile) {
      handleFileUpload();
    }
    
    // Toggle to the "Upload Pitch Deck" page after successful submission
    setIs_active(false); // This will show the upload pitch deck section
  } catch (error) {
    setSubmitError(error.response?.data?.detail || "Submission failed");
    console.error("Submission error:", error);
  } finally {
    setIsSubmitting(false);
  }
};








  const handleViewInvestorsClick = () => {
    setIs_active(!is_active); // Toggle the is_active state
  };


  // Function to reset all form fields
  const resetForm = () => {
    setInvestorTypeTags([]);
    setExperienceTags([]);
    setThesisTags([]);
    setGeographyTags([]);
    setStagesTags([]);
    setBusinessModelTags([]);
    setTechScalabilityTags([]);
    setTargetRoi(10);
    setExitHorizon(5);
    setCheckSizeMin('');
    setCheckSizeMax('');
    setPreferredOwnership(10);
    setRevenueType('Monthly Recurring Revenue (MRR)');
    setRevenueAmount('');
    setTomAmount('');
    setSomAmount('');
    setSamAmount('');
  };

  
  const handleCancel = () => {
    setViewMode("upload"); // Set viewMode back to "upload"
    setShowThesisSettings(false); // Hide the thesis settings form
  };

  const handleSaveSettings = (e) => {
    e.preventDefault();
    setSettingsCompleted(true); // Show "Upload your pitchdeck" section
    setShowSettings(false); // Hide settings modal
    // Form values are already preserved in state
  };

  // Handle Settings icon click
  const handleSettingsClick = () => {
    setSettingsCompleted(!settingsCompleted); // Toggle between settings form and upload section
  };
  
  // New function to handle starting the analysis
  const handleStartAnalysis = () => {
    if (uploadSuccess && fileUrl) {
      setCurrentView('analysis');
    } else if (!selectedFile) {
      setUploadError('Please upload a pitch deck first.');
    } else {
      // If file selected but not yet successfully uploaded
      handleFileUpload().then(() => {
        if (uploadSuccess) {
          setCurrentView('analysis');
        }
      });
    }
  };


  const handleBackToDashboard = () => {
    setCurrentView('dashboard');
  };
  
  if (currentView === 'analysis' && analysisData) {
    return <AnalysisView data={analysisData} onBack={handleBackToDashboard} />;
  }
 
  
  return (
    <div className="min-h-screen bg-gray-50 mx-4 sm:ml-24 sm:mr-24">
      <div className="p-4 sm:p-8">
        <div className="flex flex-col sm:flex-row justify-between items-center mb-8">
          <div className="mb-4 sm:mb-0">
            <h1 className="text-2xl sm:text-3xl font-semibold mb-2">
              Hi {
                localStorage.getItem('is_active') === 'true' 
                  ? localStorage.getItem('first_name') || 'Investor'
                  : localStorage.getItem('investor_name') || 'Investor'
              }, let's evaluate Startups!
            </h1>
          </div>
          <button
            className="p-2 bg-gray-100 rounded-full hover:bg-gray-200 transition-colors"
            onClick={() => setViewMode(viewMode === "settings" ? "upload" : "settings")}
          >
            {/* Button content */}
          </button>
        </div>
  
        {uploadSuccess && (
          <div className="">
            <a href={fileUrl} target="_blank" rel="noopener noreferrer">
            </a>
          </div>
        )}
  
        {uploadError && (
          <div className="mb-4 p-4 bg-red-100 text-red-700 rounded-lg">
            Error uploading file: {uploadError}
          </div>
        )}
  
        {showAnalysis && analysisData && <AnalysisView data={analysisData} />}
      </div>
  
      {/* Always show the upload section, regardless of thesis settings panel state */}
      <div className="bg-white rounded-lg shadow-lg p-6">
        <div className="mb-6">
          <div className="space-y-6">
            <div className="p-4 rounded-lg">
              <h3 className="text-lg font-medium mb-2">1. Customize your <span 
                className="text-blue-500 cursor-pointer" 
                onClick={() => setShowThesisSettings(true)}>
                Thesis Settings
              </span></h3>
              <p className="text-gray-600">De-Risk Fundraising - Save time with a curated deal flow that fits your investment thesis.</p>
            </div>
            
            <div className="p-4 rounded-lg">
              <h3 className="text-lg font-medium mb-2">2. Evaluate startups by uploading a pitch deck. Evaluations in minutes</h3>
              <div className="mt-4">
  <p className="text-sm font-medium text-gray-700 mb-2">Upload your pitchdeck:</p>
  <div className="flex flex-col space-y-4">
    <div className="relative w-full">
      <div className="flex">
        <label className="flex-shrink-0 px-4 py-2 bg-gray-100 text-gray-700 rounded-l-lg border border-gray-300 cursor-pointer hover:bg-gray-200 transition-colors">
          Choose File
          <input
            type="file"
            accept=".pdf"
            className="hidden"
            onChange={handleFileSelect}
          />
        </label>
        <div className="flex-grow border border-l-0 border-gray-300 rounded-r-lg bg-white px-3 py-2 text-gray-600 overflow-hidden text-ellipsis whitespace-nowrap">
          {selectedFile ? selectedFile.name : "No file chosen"}
        </div>
      </div>
    </div>

    <p className="text-sm text-gray-500">
      Maximum file size: 50MB
    </p>

    {uploadProgress > 0 && (
      <div className="w-full bg-gray-200 rounded-full h-2">
        <div
          className="bg-blue-500 h-2 rounded-full transition-all duration-300"
          style={{ width: `${uploadProgress}%` }}
        />
      </div>
    )}

    {uploadSuccess && fileUrl && (
      <div className="p-3 bg-green-50 text-green-700 rounded-lg flex items-center justify-between">
        <span>
          <strong>Success!</strong> Pitch deck uploaded successfully.
        </span>
        <a
          href={fileUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="text-blue-600 hover:underline"
        >
          View PDF
        </a>
      </div>
    )}

    <button
      type="button"
      disabled={isSubmitting || (!uploadSuccess && !selectedFile)}
      className={`w-full text-white py-3 px-4 rounded-lg ${
        uploadSuccess || selectedFile
          ? "bg-blue-600 hover:bg-blue-700 text-white"
          : "bg-blue-300 text-blue-600"
      } disabled:opacity-50 transition-colors`}
      onClick={handleStartAnalysis}
    >
      {isSubmitting
        ? "Processing..."
        : uploadSuccess
        ? "View Full Analysis"
        : "Start Analysis"}
    </button>
  </div>
</div>
            </div>
          </div>
        </div>
      </div>
  
      {/* Thesis Settings Side Panel - Now positioned as a right sidebar overlay */}
      <div className={`fixed top-0 right-0 h-full w-full sm:w-1/2 lg:w-1/3 bg-white shadow-lg z-50 transition-transform duration-300 transform ${showThesisSettings ? 'translate-x-0' : 'translate-x-full'} overflow-y-auto`}>
        <div className="p-6">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-2xl font-semibold">Thesis Settings</h2>
            <button 
              onClick={() => setShowThesisSettings(false)}
              className="p-2 rounded-full hover:bg-gray-100"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
          
          <form className="space-y-6">
            <div className="bg-gray-50 rounded-xl p-6 space-y-6">
              <h3 className="text-lg font-semibold">Investment Focus Areas</h3>
  
              <div className="space-y-4">
                {/* Primary Impact Areas */}
                <div className="relative" ref={thesisRef}>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Primary Impact Areas
                  </label>
                  <div className="relative">
                    <div className="w-full border border-gray-200 rounded-xl p-2 bg-white flex flex-wrap gap-2 min-h-[48px]">
                      {thesisTags.map((tag, index) => (
                        <div
                          key={index}
                          className="flex items-center gap-1 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
                        >
                          {tag}
                          <button
                            type="button"
                            onClick={() => removeThesisTag(tag)}
                            className="hover:bg-gray-200 rounded-full p-0.5"
                          >
                            <X size={14} className="text-gray-500" />
                          </button>
                        </div>
                      ))}
                      <input
                        type="text"
                        placeholder={
                          thesisTags.length === 0
                            ? "Select or type investment areas"
                            : "Add more..."
                        }
                        className="flex-1 min-w-[120px] outline-none text-sm p-1"
                        onKeyDown={addThesisTag}
                        onFocus={() => setIsThesisDropdownOpen(true)}
                      />
                    </div>
                    {isThesisDropdownOpen && (
                      <div className="absolute z-10 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg">
                        <div className="max-h-48 overflow-y-auto">
                          {thesisSuggestions.map((thesis) => (
                            <button
                              key={thesis}
                              className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 focus:bg-gray-100 focus:outline-none"
                              onClick={(e) => {
                                e.preventDefault();
                                handleThesisSelect(thesis);
                              }}
                            >
                              {thesis}
                            </button>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
  
                {/* Geography */}
                <div className="relative" ref={geographyRef}>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Geography Focus
                  </label>
                  <div className="relative">
                    <div className="w-full border border-gray-200 rounded-xl p-2 bg-white flex flex-wrap gap-2 min-h-[48px]">
                      {geographyTags.map((tag, index) => (
                        <div
                          key={index}
                          className="flex items-center gap-1 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
                        >
                          {tag}
                          <button
                            type="button"
                            onClick={() => removeGeographyTag(tag)}
                            className="hover:bg-gray-200 rounded-full p-0.5"
                          >
                            <X size={14} className="text-gray-500" />
                          </button>
                        </div>
                      ))}
                      <input
                        type="text"
                        placeholder={
                          geographyTags.length === 0
                            ? "Select or type regions"
                            : "Add more..."
                        }
                        className="flex-1 min-w-[120px] outline-none text-sm p-1"
                        onKeyDown={addGeographyTag}
                        onFocus={() => setIsGeographyDropdownOpen(true)}
                      />
                    </div>
                    {isGeographyDropdownOpen && (
                      <div className="absolute z-10 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg">
                        <div className="max-h-48 overflow-y-auto">
                          {geographySuggestions.map((geography) => (
                            <button
                              key={geography}
                              className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 focus:bg-gray-100 focus:outline-none"
                              onClick={(e) => {
                                e.preventDefault();
                                handleGeographySelect(geography);
                              }}
                            >
                              {geography}
                            </button>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
  
                {/* Startup Stages */}
                <div className="relative" ref={stagesRef}>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Preferred Startup Stages
                  </label>
                  <div className="relative">
                    <div className="w-full border border-gray-200 rounded-xl p-2 bg-white flex flex-wrap gap-2 min-h-[48px]">
                      {stagesTags.map((tag, index) => (
                        <div
                          key={index}
                          className="flex items-center gap-1 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
                        >
                          {tag}
                          <button
                            type="button"
                            onClick={() => removeStageTag(tag)}
                            className="hover:bg-gray-200 rounded-full p-0.5"
                          >
                            <X size={14} className="text-gray-500" />
                          </button>
                        </div>
                      ))}
                      <input
                        type="text"
                        placeholder={
                          stagesTags.length === 0
                            ? "Select or type stages"
                            : "Add more..."
                        }
                        className="flex-1 min-w-[120px] outline-none text-sm p-1"
                        onKeyDown={addStageTag}
                        onFocus={() => setIsStagesOpen(true)}
                      />
                    </div>
                    {isStagesOpen && (
                      <div className="absolute z-10 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg">
                        <div className="max-h-48 overflow-y-auto">
                          {startupStages.map((stage) => (
                            <button
                              key={stage}
                              className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 focus:bg-gray-100 focus:outline-none"
                              onClick={(e) => {
                                e.preventDefault();
                                handleStageSelect(stage);
                              }}
                            >
                              {stage}
                            </button>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
  
                {/* Business Model */}
                <div className="relative" ref={businessModelRef}>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Preferred Business Models
                  </label>
                  <div className="relative">
                    <div className="w-full border border-gray-200 rounded-xl p-2 bg-white flex flex-wrap gap-2 min-h-[48px]">
                      {businessModelTags.map((tag, index) => (
                        <div
                          key={index}
                          className="flex items-center gap-1 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
                        >
                          {tag}
                          <button
                            type="button"
                            onClick={() => removeBusinessModelTag(tag)}
                            className="hover:bg-gray-200 rounded-full p-0.5"
                          >
                            <X size={14} className="text-gray-500" />
                          </button>
                        </div>
                      ))}
                      <input
                        type="text"
                        placeholder={
                          businessModelTags.length === 0
                            ? "Select or type business models"
                            : "Add more..."
                        }
                        className="flex-1 min-w-[120px] outline-none text-sm p-1"
                        onKeyDown={addBusinessModelTag}
                        onFocus={() => setIsBusinessModelOpen(true)}
                      />
                    </div>
                    {isBusinessModelOpen && (
                      <div className="absolute z-10 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg">
                        <div className="max-h-48 overflow-y-auto">
                          {businessModels.map((model) => (
                            <button
                              key={model}
                              className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 focus:bg-gray-100 focus:outline-none"
                              onClick={(e) => {
                                e.preventDefault();
                                handleBusinessModelSelect(model);
                              }}
                            >
                              {model}
                            </button>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
  
                {/* Tech Scalability */}
                <div className="relative" ref={techScalabilityRef}>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Technology Scalability Focus
                  </label>
                  <div className="relative">
                    <div className="w-full border border-gray-200 rounded-xl p-2 bg-white flex flex-wrap gap-2 min-h-[48px]">
                      {techScalabilityTags.map((tag, index) => (
                        <div
                          key={index}
                          className="flex items-center gap-1 bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
                        >
                          {tag}
                          <button
                            type="button"
                            onClick={() => removeTechScalabilityTag(tag)}
                            className="hover:bg-gray-200 rounded-full p-0.5"
                          >
                            <X size={14} className="text-gray-500" />
                          </button>
                        </div>
                      ))}
                      <input
                        type="text"
                        placeholder={
                          techScalabilityTags.length === 0
                            ? "Select or type tech domains"
                            : "Add more..."
                        }
                        className="flex-1 min-w-[120px] outline-none text-sm p-1"
                        onKeyDown={addTechScalabilityTag}
                        onFocus={() => setIsTechScalabilityOpen(true)}
                      />
                    </div>
                    {isTechScalabilityOpen && (
                      <div className="absolute z-10 mt-1 w-full bg-white border border-gray-200 rounded-lg shadow-lg">
                        <div className="max-h-48 overflow-y-auto">
                          {technologyScalability.map((tech) => (
                            <button
                              key={tech}
                              className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 focus:bg-gray-100 focus:outline-none"
                              onClick={(e) => {
                                e.preventDefault();
                                handleTechScalabilitySelect(tech);
                              }}
                            >
                              {tech}
                            </button>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </div>
  
            {/* Financial Settings */}
            <div className="bg-gray-50 rounded-xl p-6 space-y-6">
              <h3 className="text-lg font-semibold">Financial Parameters</h3>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Target ROI (%)
                  </label>
                  <input
                    type="range"
                    min="10"
                    max="100"
                    value={targetRoi}
                    onChange={(e) => setTargetRoi(parseInt(e.target.value))}
                    className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                  />
                  <div className="flex justify-between text-xs text-gray-500 mt-1">
                    <span>10%</span>
                    <span>{targetRoi}%</span>
                    <span>100%</span>
                  </div>
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Exit Horizon (years)
                  </label>
                  <input
                    type="range"
                    min="1"
                    max="10"
                    value={exitHorizon}
                    onChange={(e) => setExitHorizon(parseInt(e.target.value))}
                    className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                  />
                  <div className="flex justify-between text-xs text-gray-500 mt-1">
                    <span>1</span>
                    <span>{exitHorizon} years</span>
                    <span>10</span>
                  </div>
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Preferred Ownership (%)
                  </label>
                  <input
                    type="range"
                    min="5"
                    max="50"
                    value={preferredOwnership}
                    onChange={(e) => setPreferredOwnership(parseInt(e.target.value))}
                    className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                  />
                  <div className="flex justify-between text-xs text-gray-500 mt-1">
                    <span>5%</span>
                    <span>{preferredOwnership}%</span>
                    <span>50%</span>
                  </div>
                </div>
                
                <div className="flex gap-4">
                  <div className="flex-1">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Check Size Min ($)
                    </label>
                    <input
                      type="text"
                      value={checkSizeMin}
                      onChange={(e) => setCheckSizeMin(e.target.value.replace(/[^0-9]/g, ""))}
                      placeholder="100,000"
                      className="w-full p-2 border border-gray-200 rounded-lg"
                    />
                  </div>
                  
                  <div className="flex-1">
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Check Size Max ($)
                    </label>
                    <input
                      type="text"
                      value={checkSizeMax}
                      onChange={(e) => setCheckSizeMax(e.target.value.replace(/[^0-9]/g, ""))}
                      placeholder="1,000,000"
                      className="w-full p-2 border border-gray-200 rounded-lg"
                    />
                  </div>
                </div>
              </div>
            </div>
            
            {/* Revenue & Market Size */}
            <div className="bg-gray-50 rounded-xl p-6 space-y-6">
  <h3 className="text-lg font-semibold">Revenue & Market Size Thresholds</h3>
  <div className="flex mb-4 border-b">
    <button
      type="button"
      className="py-2 px-4 border-b-2 border-blue-500 text-blue-600"
      onClick={() => setActiveTab("Traction")}
    >
      Traction
    </button>
    <button
      type="button"
      className="py-2 px-4 text-gray-600"
      onClick={() => setActiveTab("Market")}
    >
      Market Size
    </button>
  </div>
  
  <div className="space-y-4">
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-2">
        Revenue Type
      </label>
      <select
        value={revenueType}
        onChange={(e) => setRevenueType(e.target.value)}
        className="w-full p-2 border border-gray-200 rounded-lg"
      >
        {revenueOptions.map((option) => (
          <option key={option} value={option}>
            {option}
          </option>
        ))}
      </select>
    </div>
    
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-2">
        Minimum Revenue ($)
      </label>
      <input
        type="text"
        value={revenueAmount}
        onChange={handleRevenueChange}
        placeholder="100,000"
        className="w-full p-2 border border-gray-200 rounded-lg"
      />
    </div>
  </div>
  
  {/* Market tab content remains conditional */}
  {activeTab === "Market" && (
    <div className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Total Obtainable Market (TOM) ($)
        </label>
                    <input
                      type="text"
                      value={tomAmount}
                      onChange={handleTomChange}
                      placeholder="1,000,000"
                      className="w-full p-2 border border-gray-200 rounded-lg"
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Serviceable Obtainable Market (SOM) ($)
                    </label>
                    <input
                      type="text"
                      value={somAmount}
                      onChange={handleSomChange}
                      placeholder="500,000"
                      className="w-full p-2 border border-gray-200 rounded-lg"
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Serviceable Available Market (SAM) ($)
                    </label>
                    <input
                      type="text"
                      value={samAmount}
                      onChange={handleSamChange}
                      placeholder="250,000"
                      className="w-full p-2 border border-gray-200 rounded-lg"
                    />
                  </div>
                </div>
              )}
            </div>
            
            <div className="flex justify-end space-x-4">
              <button
                type="button"
                onClick={() => setShowThesisSettings(false)}
                className="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={() => {
                  handleSubmit();
                  setShowThesisSettings(false);
                }}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
              >
                Save Settings
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;


