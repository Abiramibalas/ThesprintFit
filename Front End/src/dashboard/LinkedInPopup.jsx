
import React, { useState, useEffect } from 'react';
import axios from 'axios';
import Dashboard from './Dashboard';

const LinkedInPopup = ({ onClose,onScrapeComplete }) => {
  const [linkedInProfile, setLinkedInProfile] = useState(null);
  const [linkedInUrl, setLinkedInUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);
  const [scrap,setscrap] =useState(null);

  useEffect(() => {
    // Get LinkedIn profile data from localStorage
    const profileData = localStorage.getItem('linkedin_profile');
    if (profileData) {
      setLinkedInProfile(JSON.parse(profileData));
    }
  }, []);  


  useEffect(() => {
    if (scrap) {
      onScrapeComplete={scrap}
      console.log("Investor Data:", scrap);
      
    }
  }, [scrap]);


  const handleSubmit = async (e) => {
    e.preventDefault();
  
    // Validate the URL format before submission
    if (!linkedInUrl || !linkedInUrl.includes('linkedin.com/in/')) {
      setError('Please enter a valid LinkedIn profile URL');
      return;
    }
  
    setLoading(true);
    setError(null);
  
    try {
      const token = localStorage.getItem('access');
      const email_id = localStorage.getItem("user_email");
  
      if (!token) {
        throw new Error('Authentication token not found');
      }
  
      // Make a POST request using Axios
      const response = await axios.post(
        'http://54.80.39.206:8000/scrape-investor',
        {
          linkedin_url: linkedInUrl,
          email: email_id
        },
        {
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          }
        }
      );

      if (response.data && response.data.investor_data) {
        onScrapeComplete(response.data.investor_data);
      }
      setscrap(response.data.investor_data);
     


  
      // Set a flag to trigger fetching investor data
      localStorage.setItem('fetch_investor_data', 'true');
  
      // Clear the LinkedIn popup flag
      localStorage.removeItem('show_linkedin_popup');
  
      setSuccess(true);
  
      // Close popup after 2 seconds
      setTimeout(() => {
        onClose();
      }, 2000);
  
    } catch (error) {
      console.error('Error updating LinkedIn URL:', error);
      setError(error.response?.data?.detail || error.message);
    } finally {
      setLoading(false);
    }
  };



  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-lg shadow-xl max-w-md w-full p-6 relative">
        <button 
          onClick={onClose} 
          className="absolute top-4 right-4 text-gray-500 hover:text-gray-700"
        >
          <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <line x1="18" y1="6" x2="6" y2="18"></line>
            <line x1="6" y1="6" x2="18" y2="18"></line>
          </svg>
        </button>
        
        <h2 className="text-2xl font-bold text-gray-800 mb-4">Complete Your Profile</h2>
        
        {success ? (
          <div className="bg-green-100 border-l-4 border-green-500 text-green-700 p-4 mb-4">
            Your LinkedIn URL has been successfully updated!
          </div>
        ) : (
          <>
            <p className="text-gray-600 mb-6">
              Thanks for signing in with LinkedIn! To complete your profile, please provide your LinkedIn URL.
            </p>
            
            {error && (
              <div className="bg-red-100 border-l-4 border-red-500 text-red-700 p-4 mb-4">
                {error}
              </div>
            )}
            
            <form onSubmit={handleSubmit}>
              <div className="mb-4">
                <label htmlFor="linkedinUrl" className="block text-gray-700 font-medium mb-2">
                  LinkedIn Profile URL
                </label>
                <input
                  type="url"
                  id="linkedinUrl"
                  className="w-full px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="https://www.linkedin.com/in/yourname"
                  value={linkedInUrl}
                  onChange={(e) => setLinkedInUrl(e.target.value)}
                  pattern=".*linkedin\.com\/in\/.*"
                  title="Please enter a valid LinkedIn profile URL (e.g., https://www.linkedin.com/in/yourname)"
                />
                <small className="text-gray-500 mt-1 block">
                  Example: https://www.linkedin.com/in/yourname
                </small>
              </div>
              
              <div className="flex justify-end">
                <button
                  type="button"
                  onClick={onClose}
                  className="px-4 py-2 text-gray-700 bg-gray-200 rounded-md mr-2 hover:bg-gray-300"
                >
                  Skip for now
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
                  disabled={loading}
                >
                  {loading ? 'Saving...' : 'Save'}
                </button>
              </div>
            </form>
          </>
        )}
      </div>
    </div>
  );
};

export default LinkedInPopup;