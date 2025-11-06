

// import React, { useState, useEffect } from "react";
// import DataRoomSummary from "./DataRoomSummary"; // Import the component
// import privateAPI from "../redux/privateApi"; 

// const DataRoom = () => {
//   const [pitchDecks, setPitchDecks] = useState([]);  // Initialize as empty array
//   const [selectedSummary, setSelectedSummary] = useState(null);
//   const [loading, setLoading] = useState(true);
//   const [error, setError] = useState(null);
//   const [showSummaryView, setShowSummaryView] = useState(false); // Track whether to show summary or table

//   useEffect(() => {
//     const fetchPitchData = async () => {
//       try {
//         // Get submission ID from localStorage
//         let currentSubmissionId = localStorage.getItem("currentSubmissionId");
//         let oldSubmissionId = localStorage.getItem("oldSubmissionId");
//         let isActive = JSON.parse(localStorage.getItem("is_active")); // Ensure it's parsed as a boolean
        
//         // Determine which ID to use based on is_active flag
//         let submissionId = isActive ? currentSubmissionId : oldSubmissionId;
        
//         if (!submissionId) {
//           //throw new Error('Submission ID not found in localStorage');
//         }

//         // Use privateAPI instead of fetch to automatically handle auth and token refresh
//         const response = await privateAPI.get(`/pitch/${submissionId}`);
        
//         // Extract data from response
//         const data = response.data;
        
//         // Check the structure of the response and extract the array
//         // If data is already an array, use it directly
//         if (Array.isArray(data)) {
//           setPitchDecks(data);
//         } 
//         // If data contains a property that is an array (like data.pitch_decks), use that
//         else if (data && typeof data === 'object') {
//           // Look for an array property in the response
//           const arrayData = Object.values(data).find(val => Array.isArray(val));
//           if (arrayData) {
//             setPitchDecks(arrayData);
//           } else {
//             // If data is an object but doesn't contain an array, wrap it in an array
//             setPitchDecks([data]);
//           }
//         } else {
//           throw new Error('Unexpected data format received from API');
//         }
        
//         setLoading(false);
//       } catch (err) {
//         // Handle different types of errors
//         if (err.response) {
//           // Server responded with a status code outside the 2xx range
//           if (err.response.status === 500) {
//             setError('No records found');
//           } else {
//             setError('No records found');
//           }
//         } else if (err.request) {
//           // Request was made but no response was received
//           setError('No response from server. Please check your connection.');
//         } else {
//           // Error setting up the request
//           setError(err.message);
//         }
//         setLoading(false);
//       }
//     };

//     fetchPitchData();
//   }, []);

//   const handleSummaryClick = (item) => {
//     setSelectedSummary(item);
//     setShowSummaryView(true); // Show the summary view when clicked
    
//     // Store the id and investor_id in local storage
//     localStorage.setItem('selectedPitchDeckId', item.id);
//     localStorage.setItem('selectedInvestorId', item.investor_id);
    
//     console.log(`Stored in localStorage: Pitch Deck ID ${item.id}, Investor ID ${item.investor_id}`);
//   };

//   // Function to go back to the table view
//   const handleBackClick = () => {
//     setShowSummaryView(false);
//   };

//   // Function to format the date
//   const formatDate = (dateString) => {
//     const date = new Date(dateString);
//     return date.toLocaleDateString("en-US", {
//       year: "numeric",
//       month: "short",
//       day: "numeric",
//     });
//   };

//   if (loading) return <div className="p-4">Loading pitch decks...</div>;
  
//   // Show custom error message based on the error
//   if (error) {
//     return (
//       <div className="p-4">
//         <div className="text-red-500 bg-red-50 p-4 rounded border border-red-200">
//           {error === 'No records found' ? 'No records found' : `Error: ${error}`}
//         </div>
//       </div>
//     );
//   }
  
//   // Add a check before rendering to ensure pitchDecks is an array
//   if (!Array.isArray(pitchDecks)) {
//     return <div className="p-4 text-red-500">Error: Expected pitch decks data to be an array</div>;
//   }
  
//   console.log("pitchdecks", pitchDecks);

//   return (
//     <div className="p-4">
//       <h1 className="text-2xl font-bold mb-4">Data Room</h1>
      
//       {showSummaryView && selectedSummary ? (
//         // Summary View
//         <div>
//           <button
//             onClick={handleBackClick}
//             className="mb-4 bg-gray-500 hover:bg-gray-600 text-white py-2 px-4 rounded flex items-center"
//           >
//             <span className="mr-1">←</span> Back to Data Room
//           </button>
//           <DataRoomSummary summary={selectedSummary} />
//         </div>
//       ) : (
//         // Table View
//         pitchDecks.length === 0 ? (
//           <div className="p-4">No pitch decks available.</div>
//         ) : (
//           <div className="overflow-x-auto">
//             <table className="min-w-full bg-white border border-gray-200">
//               <thead className="bg-gray-100">
//                 <tr>
//                   <th className="py-2 px-4 border-b text-left">Startup Name</th>
//                   <th className="py-2 px-4 border-b text-left">Created Date</th>
//                   <th className="py-2 px-4 border-b text-left">Actions</th>
//                 </tr>
//               </thead>
//               <tbody>
//                 {pitchDecks.map((item) => (
//                   <tr key={item.id} className="hover:bg-gray-50">
//                     <td className="py-2 px-4 border-b">{item.startup_name}</td>
//                     <td className="py-2 px-4 border-b">{formatDate(item.creation_date)}</td>
//                     <td className="py-2 px-4 border-b">
//                       <button
//                         onClick={() => handleSummaryClick(item)}
//                         className="bg-teal-500 hover:bg-teal-600 text-white py-1 px-3 rounded"
//                       >
//                         Executive Summary
//                       </button>
//                       <a
//                         href={item.s3_url}
//                         target="_blank"
//                         rel="noopener noreferrer"
//                         className="bg-green-500 hover:bg-green-600 text-white py-1 px-3 rounded ml-2"
//                       >
//                         View Pitch Deck
//                       </a>
//                     </td>
//                   </tr>
//                 ))}
//               </tbody>
//             </table>
//           </div>
//         )
//       )}
//     </div>
//   );
// };

// export default DataRoom;










import React, { useState, useEffect } from "react";
import DataRoomSummary from "./DataRoomSummary";
import privateAPI from "../redux/privateApi";

const DataRoom = () => {
  const [pitchDecks, setPitchDecks] = useState([]);
  const [selectedSummary, setSelectedSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showSummaryView, setShowSummaryView] = useState(false);
  const [isMobile, setIsMobile] = useState(window.innerWidth < 768);

  // Add resize listener to detect mobile vs desktop
  useEffect(() => {
    const handleResize = () => {
      setIsMobile(window.innerWidth < 768);
    };

    window.addEventListener("resize", handleResize);
    return () => window.removeEventListener("resize", handleResize);
  }, []);

  useEffect(() => {
    const fetchPitchData = async () => {
      try {
        // Get submission ID from localStorage
        let currentSubmissionId = localStorage.getItem("currentSubmissionId");
        let oldSubmissionId = localStorage.getItem("oldSubmissionId");
        let isActive = JSON.parse(localStorage.getItem("is_active"));
        
        // Determine which ID to use based on is_active flag
        let submissionId = isActive ? currentSubmissionId : oldSubmissionId;
        
        if (!submissionId) {
          //throw new Error('Submission ID not found in localStorage');
        }

        // Use privateAPI instead of fetch to automatically handle auth and token refresh
        const response = await privateAPI.get(`/pitch/${submissionId}`);
        
        // Extract data from response
        const data = response.data;
        
        // Check the structure of the response and extract the array
        // If data is already an array, use it directly
        if (Array.isArray(data)) {
          setPitchDecks(data);
        } 
        // If data contains a property that is an array (like data.pitch_decks), use that
        else if (data && typeof data === 'object') {
          // Look for an array property in the response
          const arrayData = Object.values(data).find(val => Array.isArray(val));
          if (arrayData) {
            setPitchDecks(arrayData);
          } else {
            // If data is an object but doesn't contain an array, wrap it in an array
            setPitchDecks([data]);
          }
        } else {
          throw new Error('Unexpected data format received from API');
        }
        
        setLoading(false);
      } catch (err) {
        // Handle different types of errors
        if (err.response) {
          // Server responded with a status code outside the 2xx range
          if (err.response.status === 500) {
            setError('No records found');
          } else {
            setError('No records found');
          }
        } else if (err.request) {
          // Request was made but no response was received
          setError('No response from server. Please check your connection.');
        } else {
          // Error setting up the request
          setError(err.message);
        }
        setLoading(false);
      }
    };

    fetchPitchData();
  }, []);

  const handleSummaryClick = (item) => {
    setSelectedSummary(item);
    setShowSummaryView(true);
    
    // Store the id and investor_id in local storage
    localStorage.setItem('selectedPitchDeckId', item.id);
    localStorage.setItem('selectedInvestorId', item.investor_id);
    
    console.log(`Stored in localStorage: Pitch Deck ID ${item.id}, Investor ID ${item.investor_id}`);
  };

  const handleBackClick = () => {
    setShowSummaryView(false);
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString("en-US", {
      year: "numeric",
      month: "short",
      day: "numeric",
    });
  };

  if (loading) return <div className="p-4">Loading pitch decks...</div>;
  
  if (error) {
    return (
      <div className="p-4">
        <div className="text-red-500 bg-red-50 p-4 rounded border border-red-200">
          {error === 'No records found' ? 'No records found' : `Error: ${error}`}
        </div>
      </div>
    );
  }
  
  if (!Array.isArray(pitchDecks)) {
    return <div className="p-4 text-red-500">Error: Expected pitch decks data to be an array</div>;
  }
  
  console.log("pitchdecks", pitchDecks);

  // Mobile card view for pitch decks
  const MobileView = () => (
    <div className="space-y-4">
      {pitchDecks.map((item) => (
        <div key={item.id} className="bg-white p-4 rounded-lg shadow border border-gray-200">
          <div className="font-medium text-lg mb-1">{item.startup_name}</div>
          <div className="text-gray-500 text-sm mb-3">{formatDate(item.creation_date)}</div>
          <div className="flex flex-col space-y-2">
            <button
              onClick={() => handleSummaryClick(item)}
              className=" text-white py-2 px-4 rounded w-full text-center"
              style={{
                backgroundColor: '#007bff',  // Corrected inline style syntax
              }}
            >
              Executive Summary
            </button>
            <a
              href={item.s3_url}
              target="_blank"
              rel="noopener noreferrer"
              className=" text-white py-2 px-4 rounded w-full text-center"
              style={{
                backgroundColor: '#007bff',  // Corrected inline style syntax
              }}
            >
              View Pitch Deck
            </a>
          </div>
        </div>
      ))}
    </div>
  );

  // Desktop table view for pitch decks
  const DesktopView = () => (
    <div className="overflow-x-auto">
      <table className="min-w-full bg-white border border-gray-200">
        <thead className="bg-gray-100">
          <tr>
            <th className="py-2 px-4 border-b text-left">Startup Name</th>
            <th className="py-2 px-4 border-b text-left">Created Date</th>
            <th className="py-2 px-4 border-b text-left">Actions</th>
          </tr>
        </thead>
        <tbody>
          {pitchDecks.map((item) => (
            <tr key={item.id} className="hover:bg-gray-50">
              <td className="py-2 px-4 border-b">{item.startup_name}</td>
              <td className="py-2 px-4 border-b">{formatDate(item.creation_date)}</td>
              <td className="py-2 px-4 border-b">
                <button
                  onClick={() => handleSummaryClick(item)}
                  className="text-white py-1 px-3 rounded"
                  style={{
                    backgroundColor: '#007bff',  // Corrected inline style syntax
                  }}
                >
                  Executive Summary
                </button>
                <a
                  href={item.s3_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className=" text-white py-1 px-3 rounded ml-2"
                  style={{
                    backgroundColor: '#007bff',  // Corrected inline style syntax
                  }}
                >
                  View Pitch Deck
                </a>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );

  return (
    <div className="p-4">
      <h1 className="text-2xl font-bold mb-4">Data Room</h1>
      
      {showSummaryView && selectedSummary ? (
        // Summary View
        <div>
          <button
            onClick={handleBackClick}
            className="mb-4 bg-gray-500 hover:bg-gray-600 text-white py-2 px-4 rounded flex items-center"
          >
            <span className="mr-1">←</span> Back to Data Room
          </button>
          <DataRoomSummary summary={selectedSummary} />
        </div>
      ) : (
        // Table View based on screen size
        pitchDecks.length === 0 ? (
          <div className="p-4">No pitch decks available.</div>
        ) : (
          isMobile ? <MobileView /> : <DesktopView />
        )
      )}
    </div>
  );
};

export default DataRoom;