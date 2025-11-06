// import React, { useState, useEffect } from 'react';
// import privateAPI from '../redux/privateApi';
// import { 
//   AlertCircle, 
//   CheckCircle, 
//   Info, 
//   TrendingUp, 
//   Zap, 
//   Shield, 
//   Briefcase, 
//   Users, 
//   FileText, 
//   ChevronDown, 
//   ChevronUp,
//   ThumbsUp,
//   ThumbsDown,
//   Lightbulb
// } from 'lucide-react';

// const AnalysisView = () => {
//   const [analysisData, setAnalysisData] = useState(null);
//   const [loading, setLoading] = useState(true);
//   const [error, setError] = useState(null);
//   const [expandedSections, setExpandedSections] = useState({
//     signalStrength: true,
//     innovationIndex: false,
//     marketPulse: false,
//     thesisFit: false,
//     startupProfile: false,
//     externalValidation: false
//   });

//   const toggleSection = (section) => {
//     setExpandedSections(prev => ({
//       ...prev,
//       [section]: !prev[section]
//     }));
//   };

//   useEffect(() => {
//     const fetchAnalysis = async () => {
//       try {
//         // Get the IDs from localStorage
//         const comparisonId = localStorage.getItem("id");

//         let currentSubmissionId = localStorage.getItem("currentSubmissionId");
//         let oldSubmissionId = localStorage.getItem("oldSubmissionId");
//         let isActive = JSON.parse(localStorage.getItem("is_active")); // Ensure it's parsed as a boolean
        
//         // Determine which ID to use based on is_active flag
//         let submissionId = isActive ? currentSubmissionId : oldSubmissionId;

//         if (!comparisonId || !submissionId) {
//           throw new Error("Missing required IDs for analysis");
//         }

//         // Make API request using Axios instance with token refresh
//         const response = await privateAPI.get(`/analysis/${comparisonId}`, {
//           params: { investor_id: submissionId },
//         });

//         setAnalysisData(response.data);
//       } catch (error) {
//         console.error("Error fetching analysis data:", error);
//         setError(error.message);
//       } finally {
//         setLoading(false);
//       }
//     };

//     fetchAnalysis();
//   }, []);

//   // Helper function to determine score color
//   const getScoreColor = (score) => {
//     if (score >= 80) return 'text-green-600';
//     if (score >= 60) return 'text-yellow-600';
//     return 'text-red-600';
//   };

//   // Helper for validation status icon
//   const ValidationIcon = ({ status }) => {
//     if (status === 'Validated') return <CheckCircle className="w-5 h-5 text-green-600" />;
//     if (status === 'Partially Validated') return <Info className="w-5 h-5 text-yellow-600" />;
//     return <AlertCircle className="w-5 h-5 text-red-600" />;
//   };

//   if (loading) {
//     return (
//       <div className="flex items-center justify-center h-64">
//         <div className="text-lg font-medium">Loading analysis data...</div>
//       </div>
//     );
//   }

//   if (error) {
//     return (
//       <div className="bg-red-50 border border-red-200 rounded-lg p-4">
//         <div className="flex items-center">
//           <AlertCircle className="w-6 h-6 text-red-600 mr-2" />
//           <h3 className="text-lg font-medium text-red-800">Error Loading Analysis</h3>
//         </div>
//         <p className="mt-2 text-red-700">{error}</p>
//         <button 
//           className="mt-3 bg-red-100 text-red-800 px-4 py-2 rounded-md hover:bg-red-200"
//           onClick={() => window.location.reload()}
//         >
//           Retry
//         </button>
//       </div>
//     );
//   }

//   if (!analysisData) {
//     return (
//       <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
//         <div className="flex items-center">
//           <Info className="w-6 h-6 text-yellow-600 mr-2" />
//           <h3 className="text-lg font-medium text-yellow-800">No Analysis Data Available</h3>
//         </div>
//         <p className="mt-2 text-yellow-700">No analysis data was found for this startup.</p>
//       </div>
//     );
//   }

//   const { 
//     startup_name,
//     thesis_fit_score,
//     executive_summary,
//     full_result
//   } = analysisData;

//   const {
//     detailed_analysis,
//     structured_pitch_analysis,
//     external_validation
//   } = full_result || {};

 

//   const executiveSummaryData = executive_summary || full_result?.executive_summary;

//   return (
//     <div className="bg-white rounded-lg shadow-lg overflow-hidden">
//       {/* Header */}
//       <div className="bg-gradient-to-r from-blue-700 to-indigo-800 p-6 text-white">
//         <div className="flex justify-between items-center">
//           <div>
//             <h1 className="text-2xl font-bold">{startup_name || "Startup Analysis"}</h1>
//             <p className="text-blue-100 mt-1">Investment Analysis Report</p>
//           </div>
//           <div className="text-center">
//             <div className="text-5xl font-bold">{thesis_fit_score || 0}</div>
//             <div className="text-sm uppercase tracking-wider mt-1">Thesis Fit Score</div>
//           </div>
//         </div>
//       </div>

//       {/* Main content */}
//       <div className="p-6">

//         {/* Signal Strength */}
//         {detailed_analysis?.['Signal Strength'] && (
//           <div className="mb-4 border border-gray-200 rounded-lg overflow-hidden">
//             <div 
//               className="bg-gray-50 p-4 flex justify-between items-center cursor-pointer hover:bg-gray-100"
//               onClick={() => toggleSection('signalStrength')}
//             >
//               <div className="flex items-center">
//                 <Zap className="w-5 h-5 text-yellow-500 mr-2" />
//                 <h3 className="font-semibold">Signal Strength Analysis</h3>
                
//               </div>
//               {expandedSections.signalStrength ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
//             </div>
            
//             {expandedSections.signalStrength && (
//               <div className="p-4">
//                 {/* Summary Explanation */}
//                 <div className="mb-4 bg-gray-50 p-3 rounded border">
//                   <h4 className="font-medium mb-2">Summary</h4>
//                   <p className="text-sm text-gray-700">{detailed_analysis['Signal Strength'].explanation}</p>
//                 </div>
                
//                 {/* Criterion Scores */}
//                 {detailed_analysis['Signal Strength'].criterion_scores && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Assessment Criteria</h4>
//                     <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
//                       {Object.entries(detailed_analysis['Signal Strength'].criterion_scores).map(([key, value]) => (
//                         <div key={key} className="border rounded p-3">
//                           <div className="flex justify-between items-center mb-1">
//                             <span className="text-sm capitalize">{key.replace(/_/g, ' ')}</span>
//                             <span className={`text-sm font-medium px-2 py-0.5 rounded ${
//                               value >= 70 ? 'bg-green-100 text-green-800' :
//                               value >= 50 ? 'bg-yellow-100 text-yellow-800' :
//                               'bg-red-100 text-red-800'
//                             }`}>{value}/100</span>
//                           </div>
//                           <div className="w-full bg-gray-200 rounded-full h-2.5">
//                             <div className={`h-2.5 rounded-full ${
//                               value >= 70 ? 'bg-green-500' :
//                               value >= 50 ? 'bg-yellow-500' :
//                               'bg-red-500'
//                             }`} style={{ width: `${value}%` }}></div>
//                           </div>
//                         </div>
//                       ))}
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Strengths and Weaknesses */}
//                 {(detailed_analysis['Signal Strength'].strengths || detailed_analysis['Signal Strength'].weaknesses) && (
//                   <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
//                     {detailed_analysis['Signal Strength'].strengths && (
//                       <div>
//                         <h4 className="font-medium mb-2 text-green-700 flex items-center">
//                           <ThumbsUp className="w-4 h-4 mr-1" /> Key Strengths
//                         </h4>
//                         <ul className="list-disc pl-5 space-y-2">
//                           {detailed_analysis['Signal Strength'].strengths.map((strength, idx) => (
//                             <li key={idx} className="text-sm text-gray-700">{strength}</li>
//                           ))}
//                         </ul>
//                       </div>
//                     )}
//                     {detailed_analysis['Signal Strength'].weaknesses && (
//                       <div>
//                         <h4 className="font-medium mb-2 text-red-700 flex items-center">
//                           <ThumbsDown className="w-4 h-4 mr-1" /> Key Weaknesses
//                         </h4>
//                         <ul className="list-disc pl-5 space-y-2">
//                           {detailed_analysis['Signal Strength'].weaknesses.map((weakness, idx) => (
//                             <li key={idx} className="text-sm text-gray-700">{weakness}</li>
//                           ))}
//                         </ul>
//                       </div>
//                     )}
//                   </div>
//                 )}
                
//                 {/* Detailed Analysis */}
//                 {detailed_analysis['Signal Strength'].detailed_analysis && (
//                   <div className="mt-4">
//                     <h4 className="font-medium mb-2">Detailed Analysis</h4>
//                     <div className="border rounded p-3 bg-gray-50">
//                       <p className="text-sm text-gray-700">{detailed_analysis['Signal Strength'].detailed_analysis}</p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Recommendation */}
//                 <div className="mt-4 p-4 bg-blue-50 border border-blue-100 rounded">
//                   <h4 className="font-medium mb-1 text-blue-800 flex items-center">
//                     <Lightbulb className="w-5 h-5 mr-2" /> Signal Strength Assessment
//                   </h4>
//                   <div className="flex items-center mt-2">
//                     <div className="w-full bg-gray-200 rounded-full h-4">
//                       <div 
//                         className={`h-4 rounded-full ${
//                           (detailed_analysis['Signal Strength'].score || detailed_analysis['Signal Strength'].evaluation_score || 0) >= 70 ? 'bg-green-500' :
//                           (detailed_analysis['Signal Strength'].score || detailed_analysis['Signal Strength'].evaluation_score || 0) >= 50 ? 'bg-yellow-500' :
//                           'bg-red-500'
//                         }`} 
//                         style={{ width: `${detailed_analysis['Signal Strength'].score || detailed_analysis['Signal Strength'].evaluation_score || 0}%` }}
//                       ></div>
//                     </div>
//                     <span className="ml-3 font-bold">
//                       {detailed_analysis['Signal Strength'].score || detailed_analysis['Signal Strength'].evaluation_score || 0}/100
//                     </span>
//                   </div>
//                   <p className="text-sm text-blue-800 mt-3 font-medium">
//                     {detailed_analysis['Signal Strength'].label || 
//                      ((detailed_analysis['Signal Strength'].score || detailed_analysis['Signal Strength'].evaluation_score || 0) >= 70 ? "Strong" : 
//                       (detailed_analysis['Signal Strength'].score || detailed_analysis['Signal Strength'].evaluation_score || 0) >= 50 ? "Moderate" : 
//                       "Weak")} Signal Strength
//                   </p>
//                 </div>
//               </div>
//             )}
//           </div>
//         )}

//         {/* Innovation Index */}
//         {detailed_analysis?.['Innovation Index'] && (
//           <div className="mb-4 border border-gray-200 rounded-lg overflow-hidden">
//             <div 
//               className="bg-gray-50 p-4 flex justify-between items-center cursor-pointer hover:bg-gray-100"
//               onClick={() => toggleSection('innovationIndex')}
//             >
//               <div className="flex items-center">
//                 <Zap className="w-5 h-5 text-purple-500 mr-2" />
//                 <h3 className="font-semibold">Innovation Index</h3>
//               </div>
//               {expandedSections.innovationIndex ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
//             </div>
            
//             {expandedSections.innovationIndex && (
//               <div className="p-4">
//                 <p className="mb-4 text-gray-700">{detailed_analysis['Innovation Index'].explanation}</p>
                
//                 <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
//                   <div className="bg-gray-50 p-3 rounded border">
//                     <div className="flex justify-between items-center">
//                       <span className="text-sm font-medium">Technology Score</span>
//                       <span className={`font-medium ${getScoreColor(detailed_analysis['Innovation Index'].tech_score)}`}>
//                         {detailed_analysis['Innovation Index'].tech_score}/100
//                       </span>
//                     </div>
//                   </div>
//                   <div className="bg-gray-50 p-3 rounded border">
//                     <div className="flex justify-between items-center">
//                       <span className="text-sm font-medium">Team Score</span>
//                       <span className={`font-medium ${getScoreColor(detailed_analysis['Innovation Index'].team_score)}`}>
//                         {detailed_analysis['Innovation Index'].team_score}/100
//                       </span>
//                     </div>
//                   </div>
//                 </div>
                
//                 <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
//                   <div>
//                     <h4 className="font-medium mb-2 text-green-700">Strengths</h4>
//                     <ul className="list-disc pl-5 space-y-1">
//                       {detailed_analysis['Innovation Index'].strengths?.map((strength, idx) => (
//                         <li key={idx} className="text-sm text-gray-700">{strength}</li>
//                       ))}
//                     </ul>
//                   </div>
//                   <div>
//                     <h4 className="font-medium mb-2 text-red-700">Weaknesses</h4>
//                     <ul className="list-disc pl-5 space-y-1">
//                       {detailed_analysis['Innovation Index'].weaknesses?.map((weakness, idx) => (
//                         <li key={idx} className="text-sm text-gray-700">{weakness}</li>
//                       ))}
//                     </ul>
//                   </div>
//                 </div>
//               </div>
//             )}
//           </div>
//         )} 

        

//         {/* Market Pulse */}
//         {detailed_analysis?.['Market Pulse'] && (
//           <div className="mb-4 border border-gray-200 rounded-lg overflow-hidden">
//             <div 
//               className="bg-gray-50 p-4 flex justify-between items-center cursor-pointer hover:bg-gray-100"
//               onClick={() => toggleSection('marketPulse')}
//             >
//               <div className="flex items-center">
//                 <TrendingUp className="w-5 h-5 text-blue-500 mr-2" />
//                 <h3 className="font-semibold">Market Pulse</h3>
//               </div>
//               {expandedSections.marketPulse ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
//             </div>
            
//             {expandedSections.marketPulse && (
//               <div className="p-4">
//                 <p className="mb-4 text-gray-700">{detailed_analysis['Market Pulse'].explanation}</p>
                
//                 <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
//                   <div className="bg-gray-50 p-3 rounded border">
//                     <div className="flex justify-between items-center">
//                       <span className="text-sm font-medium">Market Fit Score</span>
//                       <span className={`font-medium ${getScoreColor(detailed_analysis['Market Pulse'].market_fit_score)}`}>
//                         {detailed_analysis['Market Pulse'].market_fit_score}/100
//                       </span>
//                     </div>
//                   </div>
//                   <div className="bg-gray-50 p-3 rounded border">
//                     <div className="flex justify-between items-center">
//                       <span className="text-sm font-medium">Traction Score</span>
//                       <span className={`font-medium ${getScoreColor(detailed_analysis['Market Pulse'].traction_score)}`}>
//                         {detailed_analysis['Market Pulse'].traction_score}/100
//                       </span>
//                     </div>
//                   </div>
//                 </div>
                
//                 <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
//                   <div>
//                     <h4 className="font-medium mb-2 text-green-700">Strengths</h4>
//                     <ul className="list-disc pl-5 space-y-1">
//                       {detailed_analysis['Market Pulse'].strengths?.map((strength, idx) => (
//                         <li key={idx} className="text-sm text-gray-700">{strength}</li>
//                       ))}
//                     </ul>
//                   </div>
//                   <div>
//                     <h4 className="font-medium mb-2 text-red-700">Weaknesses</h4>
//                     <ul className="list-disc pl-5 space-y-1">
//                       {detailed_analysis['Market Pulse'].weaknesses?.map((weakness, idx) => (
//                         <li key={idx} className="text-sm text-gray-700">{weakness}</li>
//                       ))}
//                     </ul>
//                   </div>
//                 </div>
                
//                 {detailed_analysis['Market Pulse'].analysis && (
//                   <div className="mt-4 p-3 bg-blue-50 border border-blue-100 rounded">
//                     <h4 className="font-medium mb-1 text-blue-800">Analysis</h4>
//                     <p className="text-sm text-blue-800">{detailed_analysis['Market Pulse'].analysis}</p>
//                   </div>
//                 )}
//               </div>
//             )}
//           </div>
//         )}










//        {/* Thesis Fit */}
// {detailed_analysis?.['Thesis Fit'] && (
//   <div className="mb-4 border border-gray-200 rounded-lg overflow-hidden">
//     <div
//       className="bg-gray-50 p-4 flex justify-between items-center cursor-pointer hover:bg-gray-100"
//       onClick={() => toggleSection('thesisFit')}
//     >
//       <div className="flex items-center">
//         <Briefcase className="w-5 h-5 text-green-500 mr-2" />
//         <h3 className="font-semibold">Thesis Fit</h3>
//       </div>
//       {expandedSections.thesisFit ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
//     </div>
    
//     {expandedSections.thesisFit && (
//       <div className="p-4">
//         <div className="mb-4">
//           <h4 className="font-medium mb-2">Thesis Fit Metrics</h4>
//           <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
//             {Object.entries(detailed_analysis['Thesis Fit'].category_scores || {}).map(([key, value]) => (
//               <div key={key} className="border rounded p-3">
//                 <div className="flex justify-between items-center mb-1">
//                   <span className="text-sm">{key.replace(/_/g, ' ')}</span>
//                   <span className={`font-medium ${getScoreColor(value.score)}`}>
//                     {value.score}%
//                   </span>
//                 </div>
//                 <p className="text-xs text-gray-500">{value.label}</p>
//                 <p className="text-sm text-gray-600 mt-1">{value.evidence[0]}</p>
//               </div>
//             ))}
//           </div>
//         </div>
        
//         <div className="bg-gray-50 p-4 rounded-lg border mt-4">
//           <h4 className="font-medium mb-3">Overall Thesis Fit Assessment</h4>
//           <div className="flex items-center mb-3">
//             <span className="text-sm font-medium mr-2">Weighted Average:</span>
//             <span className={`font-bold ${getScoreColor(detailed_analysis['Thesis Fit'].thesis_fit_score)}`}>
//               {detailed_analysis['Thesis Fit'].thesis_fit_score}%
//             </span>
//           </div>
          
//           <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
//             <div>
//               <h5 className="text-sm font-medium text-green-700 mb-2">Key Strengths</h5>
//               <ul className="list-disc pl-5 space-y-1">
//                 {detailed_analysis['Thesis Fit'].strongest_alignment_points?.map((strength, idx) => (
//                   <li key={idx} className="text-sm text-gray-700">
//                     <strong>{strength.factor}:</strong> {strength.evidence}
//                   </li>
//                 ))}
//               </ul>
//             </div>
//             <div>
//               <h5 className="text-sm font-medium text-red-700 mb-2">Key Weaknesses</h5>
//               <ul className="list-disc pl-5 space-y-1">
//                 {detailed_analysis['Thesis Fit'].concerning_misalignment_points?.map((weakness, idx) => (
//                   <li key={idx} className="text-sm text-gray-700">
//                     <strong>{weakness.factor}:</strong> {weakness.evidence}
//                   </li>
//                 ))}
//               </ul>
//             </div>
//           </div>
          
//           <div className="mt-4">
//             <h5 className="text-sm font-medium mb-2">Recommendation</h5>
//             <div className={`p-3 rounded ${detailed_analysis['Thesis Fit'].overall_recommendation === 'Not Aligned' ? 'bg-red-50 text-red-700' : 'bg-green-50 text-green-700'}`}>
//               <p className="font-medium">{detailed_analysis['Thesis Fit'].overall_recommendation}</p>
//               <p className="text-sm mt-1">{detailed_analysis['Thesis Fit'].detailed_recommendation}</p>
//             </div>
//           </div>
//         </div>
//       </div>
//     )}
//   </div>
// )}

//       </div>
      
//       {/* Footer */}
      
//     </div>
//   );
// };

// export default AnalysisView;




















//// first checking code-------------------------------------------------------------------



// import React, { useState, useEffect } from 'react';
// import privateAPI from '../redux/privateApi';
// import { 
//   AlertCircle, 
//   CheckCircle, 
//   Info, 
//   TrendingUp, 
//   Zap, 
//   Shield, 
//   Briefcase, 
//   Users, 
//   FileText, 
//   ChevronDown, 
//   ChevronUp,
//   ThumbsUp,
//   ThumbsDown,
//   Lightbulb
// } from 'lucide-react';

// const AnalysisView = () => {
//   const [analysisData, setAnalysisData] = useState(null);
//   const [loading, setLoading] = useState(true);
//   const [error, setError] = useState(null);
//   const [expandedSections, setExpandedSections] = useState({
//     signalStrength: true,
//     innovationIndex: false,
//     marketPulse: false,
//     thesisFitScore: false
//   });

//   const toggleSection = (section) => {
//     setExpandedSections(prev => ({
//       ...prev,
//       [section]: !prev[section]
//     }));
//   };

//   useEffect(() => {
//     const fetchAnalysis = async () => {
//       try {
//         // Get the IDs from localStorage
//         const comparisonId = localStorage.getItem("id");

//         let currentSubmissionId = localStorage.getItem("currentSubmissionId");
//         let oldSubmissionId = localStorage.getItem("oldSubmissionId");
//         let isActive = JSON.parse(localStorage.getItem("is_active")); // Ensure it's parsed as a boolean
        
//         // Determine which ID to use based on is_active flag
//         let submissionId = isActive ? currentSubmissionId : oldSubmissionId;

//         if (!comparisonId || !submissionId) {
//           throw new Error("Missing required IDs for analysis");
//         }

//         // Make API request using Axios instance with token refresh
//         const response = await privateAPI.get(`/analysis/${comparisonId}`, {
//           params: { investor_id: submissionId },
//         });

//         // Process the response data to match our component structure
//         const processedData = processApiResponse(response.data);
//         setAnalysisData(processedData);
//       } catch (error) {
//         console.error("Error fetching analysis data:", error);
//         setError(error.message);
//       } finally {
//         setLoading(false);
//       }
//     };

//     fetchAnalysis();
//   }, []);

//   // Process the API response to match our component's expected structure
//   const processApiResponse = (data) => {
//     // Initialize the structured data object with a string for Executive Summary to avoid the object rendering error
//     const processed = {
//       "Executive Summary": typeof data.executive_summary === 'string' 
//         ? data.executive_summary 
//         : (data.full_result?.Executive_Summary || data.full_result?.startup_name || "Startup Analysis"),
//       "Signal Strength": {},
//       "Innovation Index": {},
//       "Market Pulse": {},
//       "Thesis Fit Score": {}
//     };

//     // Check if data is available in full_result
//     if (data.full_result) {
//       // Process Signal Strength
//       if (data.full_result.Signal_Strength || data.full_result["Signal Strength"]) {
//         const signalStrength = data.full_result.Signal_Strength || data.full_result["Signal Strength"] || {};
//         processed["Signal Strength"] = {
//           "Problem Overview": signalStrength["Problem Overview"] || "",
//           "Validation & Supporting Data": signalStrength["Validation & Supporting Data"] || "",
//           "External Research": signalStrength["External Research"] || "",
//           "Conclusion": signalStrength["Conclusion"] || ""
//         };
//       }

//       // Process Innovation Index
//       if (data.full_result.Innovation_Index || data.full_result["Innovation Index"]) {
//         const innovationIndex = data.full_result.Innovation_Index || data.full_result["Innovation Index"] || {};
//         processed["Innovation Index"] = {
//           "Solution Overview": innovationIndex["Solution Overview"] || "",
//           "Technology & Differentiation": innovationIndex["Technology & Differentiation"] || "",
//           "MVP Stage": innovationIndex["MVP Stage"] || "",
//           "Competitive Edge": innovationIndex["Competitive Edge"] || "",
//           "External Benchmarks": innovationIndex["External Benchmarks"] || "",
//           "Conclusion": innovationIndex["Conclusion"] || ""
//         };
//       }

//       // Process Market Pulse
//       if (data.full_result.Market_Pulse || data.full_result["Market Pulse"]) {
//         const marketPulse = data.full_result.Market_Pulse || data.full_result["Market Pulse"] || {};
//         processed["Market Pulse"] = {
//           "Market Opportunity": marketPulse["Market Opportunity"] || "",
//           "TAM/SAM/SOM": marketPulse["TAM/SAM/SOM"] || "",
//           "Growth Trends": marketPulse["Growth Trends"] || "",
//           "Business Model & Traction": marketPulse["Business Model & Traction"] || "",
//           "Revenue Model": marketPulse["Revenue Model"] || "",
//           "Financial Metrics": marketPulse["Financial Metrics"] || "",
//           "External Validation": marketPulse["External Validation"] || "",
//           "Conclusion": marketPulse["Conclusion"] || ""
//         };
//       }

//       // Process Thesis Fit Score
//       if (data.full_result.Thesis_Fit_Score || data.full_result["Thesis Fit Score"]) {
//         const thesisFitScore = data.full_result.Thesis_Fit_Score || data.full_result["Thesis Fit Score"] || {};
//         processed["Thesis Fit Score"] = {
//           "Investor Criteria & Match Breakdown": thesisFitScore["Investor Criteria & Match Breakdown"] || "",
//           "Industry Alignment": thesisFitScore["Industry Alignment"] || "",
//           "Geographical & Stage Fit": thesisFitScore["Geographical & Stage Fit"] || "",
//           "Funding & Exit": thesisFitScore["Funding & Exit"] || "",
//           "Technology & Business Model": thesisFitScore["Technology & Business Model"] || "",
//           "Overall Fit Score": thesisFitScore["Overall Fit Score"] || data.thesis_fit_score || 0,
//           "Final Recommendation": thesisFitScore["Final Recommendation"] || ""
//         };
//       }
//     } else if (data.detailed_analysis) {
//       // Fallback to detailed_analysis if full_result is not available
//       processed["Signal Strength"] = data.detailed_analysis["Signal Strength"] || {};
//       processed["Innovation Index"] = data.detailed_analysis["Innovation Index"] || {};
//       processed["Market Pulse"] = data.detailed_analysis["Market Pulse"] || {};
//       processed["Thesis Fit Score"] = {
//         ...data.detailed_analysis["Thesis Fit"] || {},
//         "Overall Fit Score": data.thesis_fit_score || 0
//       };
//     }

//     return processed;
//   };

//   // Helper function to determine score color
//   const getScoreColor = (score) => {
//     if (score >= 80) return 'text-green-600';
//     if (score >= 60) return 'text-yellow-600';
//     return 'text-red-600';
//   };

//   if (loading) {
//     return (
//       <div className="flex items-center justify-center h-64">
//         <div className="text-lg font-medium">Loading analysis data...</div>
//       </div>
//     );
//   }

//   if (error) {
//     return (
//       <div className="bg-red-50 border border-red-200 rounded-lg p-4">
//         <div className="flex items-center">
//           <AlertCircle className="w-6 h-6 text-red-600 mr-2" />
//           <h3 className="text-lg font-medium text-red-800">Error Loading Analysis</h3>
//         </div>
//         <p className="mt-2 text-red-700">{error}</p>
//         <button 
//           className="mt-3 bg-red-100 text-red-800 px-4 py-2 rounded-md hover:bg-red-200"
//           onClick={() => window.location.reload()}
//         >
//           Retry
//         </button>
//       </div>
//     );
//   }

//   if (!analysisData) {
//     return (
//       <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
//         <div className="flex items-center">
//           <Info className="w-6 h-6 text-yellow-600 mr-2" />
//           <h3 className="text-lg font-medium text-yellow-800">No Analysis Data Available</h3>
//         </div>
//         <p className="mt-2 text-yellow-700">No analysis data was found for this startup.</p>
//       </div>
//     );
//   }

//   // Extract startup name from Executive Summary - ensure it's a string
//   const startupName = typeof analysisData["Executive Summary"] === 'string' 
//     ? analysisData["Executive Summary"] 
//     : "Startup Analysis";

//   return (
//     <div className="bg-white rounded-lg shadow-lg overflow-hidden">
//       {/* Header */}
//       <div className="bg-gradient-to-r from-blue-700 to-indigo-800 p-6 text-white">
//         <div className="flex justify-between items-center">
//           <div>
//             <h1 className="text-2xl font-bold">{startupName}</h1>
//             <p className="text-blue-100 mt-1">Investment Analysis Report</p>
//           </div>
//           <div className="text-center">
            
//           </div>
//         </div>
//       </div>

//       {/* Main content */}
//       <div className="p-6">
//         {/* Signal Strength Section */}
//         {analysisData["Signal Strength"] && Object.keys(analysisData["Signal Strength"]).length > 0 && (
//           <div className="mb-4 border border-gray-200 rounded-lg overflow-hidden">
//             <div 
//               className="bg-gray-50 p-4 flex justify-between items-center cursor-pointer hover:bg-gray-100"
//               onClick={() => toggleSection('signalStrength')}
//             >
//               <div className="flex items-center">
//                 <Zap className="w-5 h-5 text-yellow-500 mr-2" />
//                 <h3 className="font-semibold">Signal Strength Analysis</h3>
//               </div>
//               {expandedSections.signalStrength ? (
//                 <ChevronUp className="w-5 h-5" />
//               ) : (
//                 <ChevronDown className="w-5 h-5" />
//               )}
//             </div>
            
//             {expandedSections.signalStrength && (
//               <div className="p-4">
//                 {/* Problem Overview */}
//                 {analysisData["Signal Strength"]["Problem Overview"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Problem Overview</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Signal Strength"]["Problem Overview"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Validation & Supporting Data */}
//                 {analysisData["Signal Strength"]["Validation & Supporting Data"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Validation & Supporting Data</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Signal Strength"]["Validation & Supporting Data"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* External Research */}
//                 {analysisData["Signal Strength"]["External Research"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">External Research</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Signal Strength"]["External Research"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Conclusion */}
//                 {analysisData["Signal Strength"]["Conclusion"] && (
//                   <div className="p-4 bg-blue-50 border border-blue-100 rounded">
//                     <h4 className="font-medium mb-1 text-blue-800 flex items-center">
//                       <Lightbulb className="w-5 h-5 mr-2" /> Conclusion
//                     </h4>
//                     <p className="text-sm text-blue-800">
//                       {analysisData["Signal Strength"]["Conclusion"]}
//                     </p>
//                   </div>
//                 )}
//               </div>
//             )}
//           </div>
//         )}

//         {/* Innovation Index Section */}
//         {analysisData["Innovation Index"] && Object.keys(analysisData["Innovation Index"]).length > 0 && (
//           <div className="mb-4 border border-gray-200 rounded-lg overflow-hidden">
//             <div 
//               className="bg-gray-50 p-4 flex justify-between items-center cursor-pointer hover:bg-gray-100"
//               onClick={() => toggleSection('innovationIndex')}
//             >
//               <div className="flex items-center">
//                 <Zap className="w-5 h-5 text-purple-500 mr-2" />
//                 <h3 className="font-semibold">Innovation Index</h3>
//               </div>
//               {expandedSections.innovationIndex ? (
//                 <ChevronUp className="w-5 h-5" />
//               ) : (
//                 <ChevronDown className="w-5 h-5" />
//               )}
//             </div>
            
//             {expandedSections.innovationIndex && (
//               <div className="p-4">
//                 {/* Solution Overview */}
//                 {analysisData["Innovation Index"]["Solution Overview"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Solution Overview</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Innovation Index"]["Solution Overview"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Technology & Differentiation */}
//                 {analysisData["Innovation Index"]["Technology & Differentiation"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Technology & Differentiation</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Innovation Index"]["Technology & Differentiation"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* MVP Stage */}
//                 {analysisData["Innovation Index"]["MVP Stage"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">MVP Stage</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Innovation Index"]["MVP Stage"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Competitive Edge */}
//                 {analysisData["Innovation Index"]["Competitive Edge"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Competitive Edge</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Innovation Index"]["Competitive Edge"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* External Benchmarks */}
//                 {analysisData["Innovation Index"]["External Benchmarks"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">External Benchmarks</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Innovation Index"]["External Benchmarks"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Conclusion */}
//                 {analysisData["Innovation Index"]["Conclusion"] && (
//                   <div className="p-4 bg-blue-50 border border-blue-100 rounded">
//                     <h4 className="font-medium mb-1 text-blue-800 flex items-center">
//                       <Lightbulb className="w-5 h-5 mr-2" /> Conclusion
//                     </h4>
//                     <p className="text-sm text-blue-800">
//                       {analysisData["Innovation Index"]["Conclusion"]}
//                     </p>
//                   </div>
//                 )}
//               </div>
//             )}
//           </div>
//         )}

//         {/* Market Pulse Section */}
//         {analysisData["Market Pulse"] && Object.keys(analysisData["Market Pulse"]).length > 0 && (
//           <div className="mb-4 border border-gray-200 rounded-lg overflow-hidden">
//             <div 
//               className="bg-gray-50 p-4 flex justify-between items-center cursor-pointer hover:bg-gray-100"
//               onClick={() => toggleSection('marketPulse')}
//             >
//               <div className="flex items-center">
//                 <TrendingUp className="w-5 h-5 text-blue-500 mr-2" />
//                 <h3 className="font-semibold">Market Pulse</h3>
//               </div>
//               {expandedSections.marketPulse ? (
//                 <ChevronUp className="w-5 h-5" />
//               ) : (
//                 <ChevronDown className="w-5 h-5" />
//               )}
//             </div>
            
//             {expandedSections.marketPulse && (
//               <div className="p-4">
//                 {/* Market Opportunity */}
//                 {analysisData["Market Pulse"]["Market Opportunity"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Market Opportunity</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Market Pulse"]["Market Opportunity"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* TAM/SAM/SOM */}
//                 {analysisData["Market Pulse"]["TAM/SAM/SOM"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">TAM/SAM/SOM</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Market Pulse"]["TAM/SAM/SOM"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Growth Trends */}
//                 {analysisData["Market Pulse"]["Growth Trends"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Growth Trends</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Market Pulse"]["Growth Trends"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Business Model & Traction */}
//                 {analysisData["Market Pulse"]["Business Model & Traction"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Business Model & Traction</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Market Pulse"]["Business Model & Traction"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Revenue Model */}
//                 {analysisData["Market Pulse"]["Revenue Model"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Revenue Model</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Market Pulse"]["Revenue Model"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Financial Metrics */}
//                 {analysisData["Market Pulse"]["Financial Metrics"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Financial Metrics</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Market Pulse"]["Financial Metrics"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* External Validation */}
//                 {analysisData["Market Pulse"]["External Validation"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">External Validation</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Market Pulse"]["External Validation"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Conclusion */}
//                 {analysisData["Market Pulse"]["Conclusion"] && (
//                   <div className="p-4 bg-blue-50 border border-blue-100 rounded">
//                     <h4 className="font-medium mb-1 text-blue-800 flex items-center">
//                       <Lightbulb className="w-5 h-5 mr-2" /> Conclusion
//                     </h4>
//                     <p className="text-sm text-blue-800">
//                       {analysisData["Market Pulse"]["Conclusion"]}
//                     </p>
//                   </div>
//                 )}
//               </div>
//             )}
//           </div>
//         )}

//         {/* Thesis Fit Score Section */}
//         {analysisData["Thesis Fit Score"] && Object.keys(analysisData["Thesis Fit Score"]).length > 0 && (
//           <div className="mb-4 border border-gray-200 rounded-lg overflow-hidden">
//             <div 
//               className="bg-gray-50 p-4 flex justify-between items-center cursor-pointer hover:bg-gray-100"
//               onClick={() => toggleSection('thesisFitScore')}
//             >
//               <div className="flex items-center">
//                 <Briefcase className="w-5 h-5 text-green-500 mr-2" />
//                 <h3 className="font-semibold">Thesis Fit Score</h3>
//               </div>
//               {expandedSections.thesisFitScore ? (
//                 <ChevronUp className="w-5 h-5" />
//               ) : (
//                 <ChevronDown className="w-5 h-5" />
//               )}
//             </div>
            
//             {expandedSections.thesisFitScore && (
//               <div className="p-4">
//                 {/* Investor Criteria & Match Breakdown */}
//                 {analysisData["Thesis Fit Score"]["Investor Criteria & Match Breakdown"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Investor Criteria & Match</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Thesis Fit Score"]["Investor Criteria & Match Breakdown"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Industry Alignment */}
//                 {analysisData["Thesis Fit Score"]["Industry Alignment"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Industry Alignment</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Thesis Fit Score"]["Industry Alignment"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Geographical & Stage Fit */}
//                 {analysisData["Thesis Fit Score"]["Geographical & Stage Fit"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Geographical & Stage Fit</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Thesis Fit Score"]["Geographical & Stage Fit"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Funding & Exit */}
//                 {analysisData["Thesis Fit Score"]["Funding & Exit"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Funding & Exit</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Thesis Fit Score"]["Funding & Exit"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Technology & Business Model */}
//                 {analysisData["Thesis Fit Score"]["Technology & Business Model"] && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Technology & Business Model</h4>
//                     <div className="bg-gray-50 p-3 rounded border">
//                       <p className="text-sm text-gray-700">
//                         {analysisData["Thesis Fit Score"]["Technology & Business Model"]}
//                       </p>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Overall Fit Score */}
//                 {analysisData["Thesis Fit Score"]["Overall Fit Score"] !== undefined && (
//                   <div className="mb-4">
//                     <h4 className="font-medium mb-2">Overall Fit Score</h4>
//                     <div className="flex items-center">
//                       <div className="w-full bg-gray-200 rounded-full h-4 mr-3">
//                         <div 
//                           className={`h-4 rounded-full ${
//                             parseInt(analysisData["Thesis Fit Score"]["Overall Fit Score"]) >= 70 ? 'bg-green-500' :
//                             parseInt(analysisData["Thesis Fit Score"]["Overall Fit Score"]) >= 50 ? 'bg-yellow-500' :
//                             'bg-red-500'
//                           }`} 
//                           style={{ width: `${analysisData["Thesis Fit Score"]["Overall Fit Score"]}%` }}
//                         ></div>
//                       </div>
//                       <span className={`font-bold ${
//                         parseInt(analysisData["Thesis Fit Score"]["Overall Fit Score"]) >= 70 ? 'text-green-600' :
//                         parseInt(analysisData["Thesis Fit Score"]["Overall Fit Score"]) >= 50 ? 'text-yellow-600' :
//                         'text-red-600'
//                       }`}>
//                         {analysisData["Thesis Fit Score"]["Overall Fit Score"]}%
//                       </span>
//                     </div>
//                   </div>
//                 )}
                
//                 {/* Final Recommendation */}
//                 {analysisData["Thesis Fit Score"]["Final Recommendation"] && (
//                   <div className="p-4 bg-blue-50 border border-blue-100 rounded">
//                     <h4 className="font-medium mb-1 text-blue-800 flex items-center">
//                       <Lightbulb className="w-5 h-5 mr-2" /> Final Recommendation
//                     </h4>
//                     <p className="text-sm text-blue-800">
//                       {analysisData["Thesis Fit Score"]["Final Recommendation"]}
//                     </p>
//                   </div>
//                 )}
//               </div>
//             )}
//           </div>
//         )}
//       </div>
//     </div>
//   );
// };

// export default AnalysisView;




















import React, { useState, useEffect } from 'react';
import privateAPI from '../redux/privateApi';
import { 
  AlertCircle, 
  CheckCircle, 
  Info, 
  TrendingUp, 
  Zap, 
  Shield, 
  Briefcase, 
  Users, 
  FileText, 
  ChevronDown, 
  ChevronUp,
  ThumbsUp,
  ThumbsDown,
  Lightbulb
} from 'lucide-react';

const AnalysisView = () => {
  const [analysisData, setAnalysisData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [expandedSections, setExpandedSections] = useState({
    signalStrength: true,
    innovationIndex: false,
    marketPulse: false,
    thesisFitScore: false
  });

  const toggleSection = (section) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  useEffect(() => {
    const fetchAnalysis = async () => {
      try {
        // Get the IDs from localStorage.....
        const comparisonId = localStorage.getItem("id");

        let currentSubmissionId = localStorage.getItem("currentSubmissionId");
        let oldSubmissionId = localStorage.getItem("oldSubmissionId");
        let isActive = JSON.parse(localStorage.getItem("is_active")); // Ensure it's parsed as a boolean
        
        // Determine which ID to use based on is_active flag
        let submissionId = isActive ? currentSubmissionId : oldSubmissionId;

        if (!comparisonId || !submissionId) {
          throw new Error("Missing required IDs for analysis");
        }

        // Make API request using Axios instance with token refresh
        const response = await privateAPI.get(`/analysis/${comparisonId}`, {
          params: { investor_id: submissionId },
        });

        // Process the response data to match our component structure
        const processedData = processApiResponse(response.data);
        setAnalysisData(processedData);
      } catch (error) {
        console.error("Error fetching analysis data:", error);
        setError(error.message);
      } finally {
        setLoading(false);
      }
    };

    fetchAnalysis();
  }, []);

  // Process the API response to match our component's expected structure
  const processApiResponse = (data) => {
    // Initialize the structured data object with a string for Executive Summary to avoid the object rendering error
    const processed = {
      "Executive Summary": typeof data.executive_summary === 'string' 
        ? data.executive_summary 
        : (data.full_result?.Executive_Summary || data.full_result?.startup_name || "Startup Analysis"),
      "Signal Strength": {},
      "Innovation Index": {},
      "Market Pulse": {},
      "Thesis Fit Score": {}
    };

    // Check if data is available in full_result
    if (data.full_result) {
      // Process Signal Strength
      if (data.full_result.Signal_Strength || data.full_result["Signal Strength"]) {
        const signalStrength = data.full_result.Signal_Strength || data.full_result["Signal Strength"] || {};
        processed["Signal Strength"] = {
          "Problem Overview": signalStrength["Problem Overview"] || "",
          "Validation & Supporting Data": signalStrength["Validation & Supporting Data"] || "",
          "External Research": signalStrength["External Research"] || "",
          "Conclusion": signalStrength["Conclusion"] || ""
        };
      }

      // Process Innovation Index
      if (data.full_result.Innovation_Index || data.full_result["Innovation Index"]) {
        const innovationIndex = data.full_result.Innovation_Index || data.full_result["Innovation Index"] || {};
        processed["Innovation Index"] = {
          "Solution Overview": innovationIndex["Solution Overview"] || "",
          "Technology & Differentiation": innovationIndex["Technology & Differentiation"] || "",
          "MVP Stage": innovationIndex["MVP Stage"] || "",
          "Competitive Edge": innovationIndex["Competitive Edge"] || "",
          "External Benchmarks": innovationIndex["External Benchmarks"] || "",
          "Conclusion": innovationIndex["Conclusion"] || ""
        };
      }

      // Process Market Pulse
      if (data.full_result.Market_Pulse || data.full_result["Market Pulse"]) {
        const marketPulse = data.full_result.Market_Pulse || data.full_result["Market Pulse"] || {};
        processed["Market Pulse"] = {
          "Market Opportunity": marketPulse["Market Opportunity"] || "",
          "TAM/SAM/SOM": marketPulse["TAM/SAM/SOM"] || "",
          "Growth Trends": marketPulse["Growth Trends"] || "",
          "Business Model & Traction": marketPulse["Business Model & Traction"] || "",
          "Revenue Model": marketPulse["Revenue Model"] || "",
          "Financial Metrics": marketPulse["Financial Metrics"] || "",
          "External Validation": marketPulse["External Validation"] || "",
          "Conclusion": marketPulse["Conclusion"] || ""
        };
      }

      // Process Thesis Fit Score
      if (data.full_result.Thesis_Fit_Score || data.full_result["Thesis Fit Score"]) {
        const thesisFitScore = data.full_result.Thesis_Fit_Score || data.full_result["Thesis Fit Score"] || {};
        processed["Thesis Fit Score"] = {
          "Investor Criteria & Match Breakdown": thesisFitScore["Investor Criteria & Match Breakdown"] || "",
          "Industry Alignment": thesisFitScore["Industry Alignment"] || "",
          "Geographical & Stage Fit": thesisFitScore["Geographical & Stage Fit"] || "",
          "Funding & Exit": thesisFitScore["Funding & Exit"] || "",
          "Technology & Business Model": thesisFitScore["Technology & Business Model"] || "",
          "Overall Fit Score": thesisFitScore["Overall Fit Score"] || data.thesis_fit_score || 0,
          "Final Recommendation": thesisFitScore["Final Recommendation"] || ""
        };
      }
    } else if (data.detailed_analysis) {
      // Fallback to detailed_analysis if full_result is not available
      processed["Signal Strength"] = data.detailed_analysis["Signal Strength"] || {};
      processed["Innovation Index"] = data.detailed_analysis["Innovation Index"] || {};
      processed["Market Pulse"] = data.detailed_analysis["Market Pulse"] || {};
      processed["Thesis Fit Score"] = {
        ...data.detailed_analysis["Thesis Fit"] || {},
        "Overall Fit Score": data.thesis_fit_score || 0
      };
    }

    return processed;
  };

  // Helper function to determine score color
  const getScoreColor = (score) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const formatExternalContent = (content) => {
    if (!content || typeof content !== 'string') return null;

    // Check if content follows the "ANALYSIS: ... SOURCES: [1] ..." format
    const analysisMatch = content.match(/ANALYSIS:(.*?)SOURCES:/s);
    const sourcesMatch = content.match(/SOURCES:(.*)/s);

    if (!analysisMatch || !sourcesMatch) return content;

    const analysisText = analysisMatch[1].trim();
    const sourcesText = sourcesMatch[1].trim();

    return (
      <div className="space-y-3">
        <div className="bg-gray-50 p-3 rounded border">
          <p className="text-sm text-gray-700 font-medium mb-1">ANALYSIS:</p>
          <p className="text-sm text-gray-700">{analysisText}</p>
        </div>
        <div className="bg-gray-50 p-3 rounded border">
          <p className="text-sm text-gray-700 font-medium mb-1">SOURCES:</p>
          <p className="text-sm text-gray-700">{sourcesText}</p>
        </div>
      </div>
    );
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-lg font-medium">Loading analysis data...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <div className="flex items-center">
          <AlertCircle className="w-6 h-6 text-red-600 mr-2" />
          <h3 className="text-lg font-medium text-red-800">Error Loading Analysis</h3>
        </div>
        <p className="mt-2 text-red-700">{error}</p>
        <button 
          className="mt-3 bg-red-100 text-red-800 px-4 py-2 rounded-md hover:bg-red-200"
          onClick={() => window.location.reload()}
        >
          Retry
        </button>
      </div>
    );
  }

  if (!analysisData) {
    return (
      <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
        <div className="flex items-center">
          <Info className="w-6 h-6 text-yellow-600 mr-2" />
          <h3 className="text-lg font-medium text-yellow-800">No Analysis Data Available</h3>
        </div>
        <p className="mt-2 text-yellow-700">No analysis data was found for this startup.</p>
      </div>
    );
  }

  // Extract startup name from Executive Summary - ensure it's a string
  const startupName = typeof analysisData["Executive Summary"] === 'string' 
    ? analysisData["Executive Summary"] 
    : "Startup Analysis";

  return (
    <div className="bg-white rounded-lg shadow-lg overflow-hidden">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-700 to-indigo-800 p-6 text-white">
        <div className="flex justify-between items-center">
          <div>
            <h1 className="text-2xl font-bold">{startupName}</h1>
            <p className="text-blue-100 mt-1">Investment Analysis Report</p>
          </div>
          <div className="text-center">
            
          </div>
        </div>
      </div>

      {/* Main content */}
      <div className="p-6">
        {/* Signal Strength Section */}
        {analysisData["Signal Strength"] && Object.keys(analysisData["Signal Strength"]).length > 0 && (
          <div className="mb-4 border border-gray-200 rounded-lg overflow-hidden">
            <div 
              className="bg-gray-50 p-4 flex justify-between items-center cursor-pointer hover:bg-gray-100"
              onClick={() => toggleSection('signalStrength')}
            >
              <div className="flex items-center">
                <Zap className="w-5 h-5 text-yellow-500 mr-2" />
                <h3 className="font-semibold">Signal Strength Analysis</h3>
              </div>
              {expandedSections.signalStrength ? (
                <ChevronUp className="w-5 h-5" />
              ) : (
                <ChevronDown className="w-5 h-5" />
              )}
            </div>
            
            {expandedSections.signalStrength && (
              <div className="p-4">
                {/* Problem Overview */}
                {analysisData["Signal Strength"]["Problem Overview"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">Problem Overview</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Signal Strength"]["Problem Overview"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* Validation & Supporting Data */}
                {analysisData["Signal Strength"]["Validation & Supporting Data"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">Validation & Supporting Data</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Signal Strength"]["Validation & Supporting Data"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* External Research */}
                {analysisData["Signal Strength"]["External Research"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">External Research</h4>
                    {formatExternalContent(analysisData["Signal Strength"]["External Research"])}
                  </div>
                )}
                
                {/* Conclusion */}
                {analysisData["Signal Strength"]["Conclusion"] && (
                  <div className="p-4 bg-blue-50 border border-blue-100 rounded">
                    <h4 className="font-medium mb-1 text-blue-800 flex items-center">
                      <Lightbulb className="w-5 h-5 mr-2" /> Conclusion
                    </h4>
                    <p className="text-sm text-blue-800">
                      {analysisData["Signal Strength"]["Conclusion"]}
                    </p>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* Innovation Index Section */}
        {analysisData["Innovation Index"] && Object.keys(analysisData["Innovation Index"]).length > 0 && (
          <div className="mb-4 border border-gray-200 rounded-lg overflow-hidden">
            <div 
              className="bg-gray-50 p-4 flex justify-between items-center cursor-pointer hover:bg-gray-100"
              onClick={() => toggleSection('innovationIndex')}
            >
              <div className="flex items-center">
                <Zap className="w-5 h-5 text-purple-500 mr-2" />
                <h3 className="font-semibold">Innovation Index</h3>
              </div>
              {expandedSections.innovationIndex ? (
                <ChevronUp className="w-5 h-5" />
              ) : (
                <ChevronDown className="w-5 h-5" />
              )}
            </div>
            
            {expandedSections.innovationIndex && (
              <div className="p-4">
                {/* Solution Overview */}
                {analysisData["Innovation Index"]["Solution Overview"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">Solution Overview</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Innovation Index"]["Solution Overview"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* Technology & Differentiation */}
                {analysisData["Innovation Index"]["Technology & Differentiation"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">Technology & Differentiation</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Innovation Index"]["Technology & Differentiation"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* MVP Stage */}
                {analysisData["Innovation Index"]["MVP Stage"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">MVP Stage</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Innovation Index"]["MVP Stage"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* Competitive Edge */}
                {analysisData["Innovation Index"]["Competitive Edge"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">Competitive Edge</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Innovation Index"]["Competitive Edge"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* External Benchmarks */}
                {analysisData["Innovation Index"]["External Benchmarks"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">External Benchmarks</h4>
                    {formatExternalContent(analysisData["Innovation Index"]["External Benchmarks"])}
                  </div>
                )}
                
                {/* Conclusion */}
                {analysisData["Innovation Index"]["Conclusion"] && (
                  <div className="p-4 bg-blue-50 border border-blue-100 rounded">
                    <h4 className="font-medium mb-1 text-blue-800 flex items-center">
                      <Lightbulb className="w-5 h-5 mr-2" /> Conclusion
                    </h4>
                    <p className="text-sm text-blue-800">
                      {analysisData["Innovation Index"]["Conclusion"]}
                    </p>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* Market Pulse Section */}
        {analysisData["Market Pulse"] && Object.keys(analysisData["Market Pulse"]).length > 0 && (
          <div className="mb-4 border border-gray-200 rounded-lg overflow-hidden">
            <div 
              className="bg-gray-50 p-4 flex justify-between items-center cursor-pointer hover:bg-gray-100"
              onClick={() => toggleSection('marketPulse')}
            >
              <div className="flex items-center">
                <TrendingUp className="w-5 h-5 text-blue-500 mr-2" />
                <h3 className="font-semibold">Market Pulse</h3>
              </div>
              {expandedSections.marketPulse ? (
                <ChevronUp className="w-5 h-5" />
              ) : (
                <ChevronDown className="w-5 h-5" />
              )}
            </div>
            
            {expandedSections.marketPulse && (
              <div className="p-4">
                {/* Market Opportunity */}
                {analysisData["Market Pulse"]["Market Opportunity"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">Market Opportunity</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Market Pulse"]["Market Opportunity"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* TAM/SAM/SOM */}
                {analysisData["Market Pulse"]["TAM/SAM/SOM"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">TAM/SAM/SOM</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Market Pulse"]["TAM/SAM/SOM"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* Growth Trends */}
                {analysisData["Market Pulse"]["Growth Trends"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">Growth Trends</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Market Pulse"]["Growth Trends"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* Business Model & Traction */}
                {analysisData["Market Pulse"]["Business Model & Traction"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">Business Model & Traction</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Market Pulse"]["Business Model & Traction"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* Revenue Model */}
                {analysisData["Market Pulse"]["Revenue Model"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">Revenue Model</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Market Pulse"]["Revenue Model"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* Financial Metrics */}
                {analysisData["Market Pulse"]["Financial Metrics"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">Financial Metrics</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Market Pulse"]["Financial Metrics"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* External Validation */}
                {analysisData["Market Pulse"]["External Validation"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">External Validation</h4>
                    {formatExternalContent(analysisData["Market Pulse"]["External Validation"])}
                  </div>
                )}
                
                {/* Conclusion */}
                {analysisData["Market Pulse"]["Conclusion"] && (
                  <div className="p-4 bg-blue-50 border border-blue-100 rounded">
                    <h4 className="font-medium mb-1 text-blue-800 flex items-center">
                      <Lightbulb className="w-5 h-5 mr-2" /> Conclusion
                    </h4>
                    <p className="text-sm text-blue-800">
                      {analysisData["Market Pulse"]["Conclusion"]}
                    </p>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* Thesis Fit Score Section */}
        {analysisData["Thesis Fit Score"] && Object.keys(analysisData["Thesis Fit Score"]).length > 0 && (
          <div className="mb-4 border border-gray-200 rounded-lg overflow-hidden">
            <div 
              className="bg-gray-50 p-4 flex justify-between items-center cursor-pointer hover:bg-gray-100"
              onClick={() => toggleSection('thesisFitScore')}
            >
              <div className="flex items-center">
                <Briefcase className="w-5 h-5 text-green-500 mr-2" />
                <h3 className="font-semibold">Thesis Fit Score</h3>
              </div>
              {expandedSections.thesisFitScore ? (
                <ChevronUp className="w-5 h-5" />
              ) : (
                <ChevronDown className="w-5 h-5" />
              )}
            </div>
            
            {expandedSections.thesisFitScore && (
              <div className="p-4">
                {/* Investor Criteria & Match Breakdown */}
                {analysisData["Thesis Fit Score"]["Investor Criteria & Match Breakdown"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">Investor Criteria & Match</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Thesis Fit Score"]["Investor Criteria & Match Breakdown"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* Industry Alignment */}
                {analysisData["Thesis Fit Score"]["Industry Alignment"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">Industry Alignment</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Thesis Fit Score"]["Industry Alignment"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* Geographical & Stage Fit */}
                {analysisData["Thesis Fit Score"]["Geographical & Stage Fit"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">Geographical & Stage Fit</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Thesis Fit Score"]["Geographical & Stage Fit"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* Funding & Exit */}
                {analysisData["Thesis Fit Score"]["Funding & Exit"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">Funding & Exit</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Thesis Fit Score"]["Funding & Exit"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* Technology & Business Model */}
                {analysisData["Thesis Fit Score"]["Technology & Business Model"] && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">Technology & Business Model</h4>
                    <div className="bg-gray-50 p-3 rounded border">
                      <p className="text-sm text-gray-700">
                        {analysisData["Thesis Fit Score"]["Technology & Business Model"]}
                      </p>
                    </div>
                  </div>
                )}
                
                {/* Overall Fit Score */}
                {analysisData["Thesis Fit Score"]["Overall Fit Score"] !== undefined && (
                  <div className="mb-4">
                    <h4 className="font-medium mb-2">Overall Fit Score</h4>
                    <div className="flex items-center">
                      {/* <div className="w-full bg-gray-200 rounded-full h-4 mr-3">
                        <div 
                          className={`h-4 rounded-full ${
                            parseInt(analysisData["Thesis Fit Score"]["Overall Fit Score"]) >= 70 ? 'bg-gray-700' :
                            parseInt(analysisData["Thesis Fit Score"]["Overall Fit Score"]) >= 50 ? 'bg-gray-700' :
                            'bg-gray-700'
                          }`} 
                          style={{ width: `${analysisData["Thesis Fit Score"]["Overall Fit Score"]}%` }}
                        ></div>
                      </div> */}
                      <span className={` ${
                        parseInt(analysisData["Thesis Fit Score"]["Overall Fit Score"]) >= 70 ? 'text-gray-600' :
                        parseInt(analysisData["Thesis Fit Score"]["Overall Fit Score"]) >= 50 ? 'text-gray-600' :
                        'text-gray-600'
                      }`}>
                        {analysisData["Thesis Fit Score"]["Overall Fit Score"]}
                      </span>
                    </div>
                  </div>
                )}
                
                {/* Final Recommendation */}
                {analysisData["Thesis Fit Score"]["Final Recommendation"] && (
                        <div className="p-4 bg-blue-50 border border-blue-100 rounded">
                          <h4 className="font-medium mb-1 text-blue-800 flex items-center">
                            <Lightbulb className="w-5 h-5 mr-2" /> Final Evaluation
                          </h4>
                          <p className="text-sm text-blue-800">
                            {analysisData["Thesis Fit Score"]["Final Recommendation"]}
                          </p>
                        </div>
                      )}
                      
                      {/* Strengths and Weaknesses in Separate Containers Outside */}
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mt-6">
                        {/* Strengths Container */}
                        <div className="bg-white border border-gray-200 rounded overflow-hidden">
                          <div className="bg-gray-50 px-4 py-2">
                            <h5 className="font-medium text-gray-800 text-sm uppercase tracking-wider">Strengths</h5>
                          </div>
                          <div className="p-4">
                            {analysisData["Thesis Fit Score"]["Strengths"] ? (
                              <div className="text-sm text-gray-700">{analysisData["Thesis Fit Score"]["Strengths"]}</div>
                            ) : (
                              <ul className="list-disc pl-5 space-y-1 text-sm text-gray-700">
                                {/* <li>Strong market opportunity</li>
                                <li>Innovative technology solution</li>
                                <li>Experienced founding team</li>
                                <li>Clear revenue model</li> */}
                              </ul>
                            )}
                          </div>
                        </div>
                        
                        {/* Weaknesses Container */}
                        <div className="bg-white border border-gray-200 rounded overflow-hidden">
                          <div className="bg-gray-50 px-4 py-2">
                            <h5 className="font-medium text-gray-800 text-sm uppercase tracking-wider">Weaknesses</h5>
                          </div>
                          <div className="p-4">
                            {analysisData["Thesis Fit Score"]["Weaknesses"] ? (
                              <div className="text-sm text-gray-700">{analysisData["Thesis Fit Score"]["Weaknesses"]}</div>
                            ) : (
                              <ul className="list-disc pl-5 space-y-1 text-sm text-gray-700">
                                {/* <li>Early stage with limited traction</li>
                                <li>Competitive market landscape</li>
                                <li>Requires significant capital investment</li>
                                <li>Regulatory challenges</li> */}
                              </ul>
                            )}
                        </div>
                      </div>
                    </div>
                  </div>
                )}
                              </div>
                
                            )}
                          </div>
                       
                      </div>
                    
                  );
                };
                

export default AnalysisView;
