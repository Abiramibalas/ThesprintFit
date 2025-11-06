
// import React, { useEffect } from "react";
// import { useNavigate } from "react-router-dom";

// const TermsandCondition = ({ onAccept, onDecline }) => {
//   const navigate = useNavigate();
  
//   // Check if 'is_active' is true in localStorage
//   const isActive = localStorage.getItem('is_active') === 'true';
  
//   // If is_active is false or not set, navigate to the dashboard
//   useEffect(() => {
//     if (!isActive) {
//       // Navigate to the dashboard
//       navigate('/dashboard');
//     }
//   }, [isActive, navigate]);

//   const handleAccept = () => {
//     if (onAccept && typeof onAccept === 'function') {
//       onAccept();
//     }
//   };

//   const handleDecline = () => {
//     if (onDecline && typeof onDecline === 'function') {
//       onDecline();
//     }
//   };

//   // If is_active is false or not set, return null (component won't render)
//   if (!isActive) {
//     return null;
//   }

//   return (
//     <div className="w-full h-full bg-white flex justify-center items-center py-8 ">
//       <div className="max-w-4xl w-full bg-white p-6 rounded-lg shadow-lg ">
//         <h1 className="text-3xl font-bold mb-6 text-center">TheSprintFit Terms and Conditions</h1>
//         <p className="mb-6 text-lg">By signing up for TheSprintFit, you agree to the following:</p>
        
//         <div className="space-y-6">
//           <div>
//             <h3 className="text-xl font-semibold">1. Confidentiality</h3>
//             <p className="text-gray-700">
//               Any proprietary information ("Confidential Information") accessed through the platform must be 
//               kept confidential. You cannot share, disclose, or use this information without permission.
//             </p>
//           </div>
          
//           <div>
//             <h3 className="text-xl font-semibold">2. Proper Use</h3>
//             <p className="text-gray-700">
//               You agree to use TheSprintFit solely for evaluating your startup or investment portfolio. 
//               Unauthorized use, such as sharing, reverse engineering, or exploiting the platform's features for 
//               competitive purposes, is prohibited.
//             </p>
//           </div>
          
//           <div>
//             <h3 className="text-xl font-semibold">3. Intellectual Property</h3>
//             <p className="text-gray-700">
//               All content and tools on TheSprintFit belong to us. You may use them but cannot modify or 
//               redistribute them without permission.
//             </p>
//           </div>
          
//           <div>
//             <h3 className="text-xl font-semibold">4. Data Protection</h3>
//             <p className="text-gray-700">
//               We securely encrypt and store your data, but acknowledge that no system is completely secure. 
//               TheSprintFit is not liable for unauthorized access unless caused by gross negligence. By signing 
//               up, you consent to our Privacy Policy regarding data use.
//             </p>
//           </div>
          
//           <div>
//             <h3 className="text-xl font-semibold">5. Limitation of Liability</h3>
//             <p className="text-gray-700">
//               TheSprintFit is not liable for indirect, incidental, or consequential damages, including loss of 
//               profits or business disruptions arising from platform use.
//             </p>
//           </div>
          
//           <div>
//             <h3 className="text-xl font-semibold">6. Changes to Terms</h3>
//             <p className="text-gray-700">
//               We may modify these Terms and Conditions at any time. Continued use of the platform means you 
//               accept any changes.
//             </p>
//           </div>
//         </div>
        
//         <p className="mt-8 mb-6 text-gray-700">
//           By clicking "Accept" or registering, you confirm that you have read and agree to these Terms, 
//           including confidentiality and non-disclosure obligations.
//         </p>
        
//         {/* Buttons */}
        // <div className="flex space-x-4">
        //   <button
        //     onClick={handleAccept}
        //     className="px-4 py-2  rounded-lg text-white "
        //     style={{
        //       backgroundColor: '#007bff',  // Corrected inline style syntax
        //     }}
        //   >
        //     Accept
        //   </button>
        //   <button
        //     onClick={handleDecline}
        //     className="px-4 py-2  rounded-lg text-white "
        //     style={{
        //       backgroundColor: '#6c757d',  // Corrected inline style syntax
        //     }}
        //   >
        //     Decline
        //   </button>
        // </div>
//       </div>
//     </div>
//   );
// };

// export default TermsandCondition;




















//  the main code for terms and condition width container--------------

// import React, { useEffect } from "react";
// import { useNavigate } from "react-router-dom";

// const TermsandCondition = ({ onAccept, onDecline }) => {
//   const navigate = useNavigate();
  
//   // Check if 'is_active' is true in localStorage
//   const isActive = localStorage.getItem('is_active') === 'true';
  
//   // If is_active is false or not set, navigate to the dashboard
//   useEffect(() => {
//     if (!isActive) {
//       // Navigate to the dashboard
//       navigate('/dashboard');
//     }
//   }, [isActive, navigate]);

//   const handleAccept = () => {
//     if (onAccept && typeof onAccept === 'function') {
//       onAccept();
//     }
//   };

//   const handleDecline = () => {
//     if (onDecline && typeof onDecline === 'function') {
//       onDecline();
//     }
//   };

//   // If is_active is false or not set, return null (component won't render)
//   if (!isActive) {
//     return null;
//   }

//   return (
//     <div className="w-full h-screen fixed top-0 left-0 bg-white flex justify-center items-start p-4  overflow-auto">
//       <div className="max-w-4xl w-full bg-white p-6 rounded-lg shadow-lg my-8">
//         {/* <h1 className="text-3xl font-bold mb-6 text-center sticky top-0 bg-white pb-4">TheSprintFit Terms and Conditions</h1> */}
        
//         <div className="space-y-6">
//         <h1 className="text-3xl font-bold mb-6 text-center  pb-4">TheSprintFit Terms and Conditions</h1>
//           <p className="mb-6 text-lg">By signing up for TheSprintFit, you agree to the following:</p>
          
//           <div>
//             <h3 className="text-xl font-semibold">1. Confidentiality</h3>
//             <p className="text-gray-700">
//               Any proprietary information ("Confidential Information") accessed through the platform must be 
//               kept confidential. You cannot share, disclose, or use this information without permission.
//             </p>
//           </div>
          
//           <div>
//             <h3 className="text-xl font-semibold">2. Proper Use</h3>
//             <p className="text-gray-700">
//               You agree to use TheSprintFit solely for evaluating your startup or investment portfolio. 
//               Unauthorized use, such as sharing, reverse engineering, or exploiting the platform's features for 
//               competitive purposes, is prohibited.
//             </p>
//           </div>
          
//           <div>
//             <h3 className="text-xl font-semibold">3. Intellectual Property</h3>
//             <p className="text-gray-700">
//               All content and tools on TheSprintFit belong to us. You may use them but cannot modify or 
//               redistribute them without permission.
//             </p>
//           </div>
          
//           <div>
//             <h3 className="text-xl font-semibold">4. Data Protection</h3>
//             <p className="text-gray-700">
//               We securely encrypt and store your data, but acknowledge that no system is completely secure. 
//               TheSprintFit is not liable for unauthorized access unless caused by gross negligence. By signing 
//               up, you consent to our Privacy Policy regarding data use.
//             </p>
//           </div>
          
//           <div>
//             <h3 className="text-xl font-semibold">5. Limitation of Liability</h3>
//             <p className="text-gray-700">
//               TheSprintFit is not liable for indirect, incidental, or consequential damages, including loss of 
//               profits or business disruptions arising from platform use.
//             </p>
//           </div>
          
//           <div>
//             <h3 className="text-xl font-semibold">6. Changes to Terms</h3>
//             <p className="text-gray-700">
//               We may modify these Terms and Conditions at any time. Continued use of the platform means you 
//               accept any changes.
//             </p>

//             <p className="mt-8 mb-6 text-gray-700">
//               By clicking "Accept" or registering, you confirm that you have read and agree to these Terms, 
//               including confidentiality and non-disclosure obligations.
//             </p>

//             <div className="flex space-x-4">
//           <button
//             onClick={handleAccept}
//             className="px-4 py-2  rounded-lg text-white "
//             style={{
//               backgroundColor: '#007bff',  // Corrected inline style syntax
//             }}
//           >
//             Accept
//           </button>
//           <button
//             onClick={handleDecline}
//             className="px-4 py-2  rounded-lg text-white "
//             style={{
//               backgroundColor: '#6c757d',  // Corrected inline style syntax
//             }}
//           >
//             Decline
//           </button>
//         </div>
//           </div>
//         </div>
//       </div>
//     </div>
//   );
// };

// export default TermsandCondition;





/// checking ---------------------

import React, { useEffect } from "react";
import { useNavigate } from "react-router-dom";

const TermsandCondition = ({ onAccept, onDecline }) => {
  const navigate = useNavigate();
  
  // Check if 'is_active' is true in localStorage
  const isActive = localStorage.getItem('is_active') === 'true';
  
  // Check if investor_name is 'unknown' in localStorage
  const investorName = localStorage.getItem('investor_name');
  const isUnknownInvestor = investorName === 'unknown';
  
  // Show terms if is_active is true OR investor_name is 'unknown'
  const shouldShowTerms = isActive || isUnknownInvestor;
  
  // If neither condition is met, navigate to the dashboard
  useEffect(() => {
    if (!shouldShowTerms) {
      // Navigate to the dashboard
      navigate('/dashboard');
    }
  }, [shouldShowTerms, navigate]);

  const handleAccept = () => {
    if (onAccept && typeof onAccept === 'function') {
      onAccept();
    }
  };

  const handleDecline = () => {
    if (onDecline && typeof onDecline === 'function') {
      onDecline();
    }
  };

  // If neither condition is met, return null (component won't render)
  if (!shouldShowTerms) {
    return null;
  }

  return (
    <div className="w-full h-screen fixed top-0 left-0 bg-white flex justify-center items-start p-4 overflow-auto">
      <div className="max-w-4xl w-full bg-white p-6 rounded-lg shadow-lg my-8">
        <div className="space-y-6">
          <h1 className="text-3xl font-bold mb-6 text-center pb-4">TheSprintFit Terms and Conditions</h1>
          <p className="mb-6 text-lg">By signing up for TheSprintFit, you agree to the following:</p>
          
          <div>
            <h3 className="text-xl font-semibold">1. Confidentiality</h3>
            <p className="text-gray-700">
              Any proprietary information ("Confidential Information") accessed through the platform must be 
              kept confidential. You cannot share, disclose, or use this information without permission.
            </p>
          </div>
          
          <div>
            <h3 className="text-xl font-semibold">2. Proper Use</h3>
            <p className="text-gray-700">
              You agree to use TheSprintFit solely for evaluating your startup or investment portfolio. 
              Unauthorized use, such as sharing, reverse engineering, or exploiting the platform's features for 
              competitive purposes, is prohibited.
            </p>
          </div>
          
          <div>
            <h3 className="text-xl font-semibold">3. Intellectual Property</h3>
            <p className="text-gray-700">
              All content and tools on TheSprintFit belong to us. You may use them but cannot modify or 
              redistribute them without permission.
            </p>
          </div>
          
          <div>
            <h3 className="text-xl font-semibold">4. Data Protection</h3>
            <p className="text-gray-700">
              We securely encrypt and store your data, but acknowledge that no system is completely secure. 
              TheSprintFit is not liable for unauthorized access unless caused by gross negligence. By signing 
              up, you consent to our Privacy Policy regarding data use.
            </p>
          </div>
          
          <div>
            <h3 className="text-xl font-semibold">5. Limitation of Liability</h3>
            <p className="text-gray-700">
              TheSprintFit is not liable for indirect, incidental, or consequential damages, including loss of 
              profits or business disruptions arising from platform use.
            </p>
          </div>
          
          <div>
            <h3 className="text-xl font-semibold">6. Changes to Terms</h3>
            <p className="text-gray-700">
              We may modify these Terms and Conditions at any time. Continued use of the platform means you 
              accept any changes.
            </p>

            <p className="mt-8 mb-6 text-gray-700">
              By clicking "Accept" or registering, you confirm that you have read and agree to these Terms, 
              including confidentiality and non-disclosure obligations.
            </p>

            <div className="flex space-x-4">
              <button
                onClick={handleAccept}
                className="px-4 py-2 rounded-lg text-white"
                style={{
                  backgroundColor: '#007bff',
                }}
              >
                Accept
              </button>
              <button
                onClick={handleDecline}
                className="px-4 py-2 rounded-lg text-white"
                style={{
                  backgroundColor: '#6c757d',
                }}
              >
                Decline
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TermsandCondition;