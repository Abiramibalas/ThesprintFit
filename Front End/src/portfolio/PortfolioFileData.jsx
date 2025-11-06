import React from 'react';
import { useNavigate } from 'react-router-dom';

const PortfolioFileData = () => {
  const navigate = useNavigate();
  
  const handleBackToDashboard = () => {
    navigate('/dashboard');
  };
  
  return (
    <div className="portfolio-container">
      <div className="header-section">
        <button 
          className="back-button mt-12"
          onClick={handleBackToDashboard}
        >
          ← Back to Dashboard
        </button>
       
      </div>
      
      <div className="user-message  mt-8">
        <p>You are currently viewing your investment portfolio details. Click "Back to Dashboard" to return to the main dashboard view.</p>
      </div>
      
    </div>
  );
};

export default PortfolioFileData;