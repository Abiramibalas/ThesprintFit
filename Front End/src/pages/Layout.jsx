
// import React, { useState } from "react";
// import { Outlet } from "react-router-dom";
// import Header from "./Header";
// import Sidebar from "./Sidebar";

// const Layout = () => {
//   const [isSidebarOpen, setIsSidebarOpen] = useState(false);


//   return (
//     <div className="flex h-screen">
//       {/* Sidebar (15% width) */}
//       <aside className={`w-[18%] min-w-[100px]  text-white p-4 lg:block ${isSidebarOpen ? "block" : "hidden"}`}>
//         <Sidebar />
//       </aside>

//       {/* Main Content (85% width) */}
//       <div className="flex flex-col w-full lg:w-[85%]">
//         {/* Header (7% height) */}
//         {/* <header className="h-[7%] bg-gray-600 text-white p-4 flex items-center justify-center">
//           <Header />
//         </header> */}

//         {/* Main Content (93% height) */}
//         <main className="h-[93%] bg-gray-100 p-4 overflow-auto">
//           <Outlet />
//         </main>
//       </div>
//     </div>
//   );
// };

// export default Layout;










import React, { useState } from "react";
import { Outlet } from "react-router-dom";
import Header from "./Header";
import Sidebar from "./Sidebar";

const Layout = () => {
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  
  const toggleSidebar = () => {
    setIsSidebarOpen(!isSidebarOpen);
  };

  return (
    <div className="flex flex-col lg:flex-row h-screen">
      {/* Mobile Header with Menu Toggle bg-gray-700 */}
      <div className="lg:hidden bg-gray-50 text-white p-4 flex items-center justify-between">
        <button 
          onClick={toggleSidebar}
          className="text-black focus:outline-none"
        >
          <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
          </svg>
        </button>
        {/* <div className="text-xl font-bold">Your App</div> */}
      </div>

      {/* Sidebar */}
      <aside 
        className={`
          bg-gray-800 text-white 
          ${isSidebarOpen ? 'block' : 'hidden'} 
          lg:block 
          fixed lg:static 
          inset-0 z-40 
          w-64 lg:w-[18%] 
          lg:min-w-[100px] 
          overflow-y-auto
          transition-all duration-300
          lg:h-screen
          h-full
        `}
        style={{
          backgroundColor: '#2D2427',  // Corrected inline style syntax
        }}
      >
        <div className="p-4">
          <div className="flex lg:hidden justify-end">
            <button 
              onClick={toggleSidebar}
              className="text-white focus:outline-none"
            >
              <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
          <Sidebar />
        </div>
      </aside>

      {/* Overlay for mobile */}
      {isSidebarOpen && (
        <div 
          className="fixed inset-0 bg-black bg-opacity-50 z-30 lg:hidden" 
          onClick={toggleSidebar}
        ></div>
      )}

      {/* Main Content */}
      <div className="flex flex-col flex-1 lg:w-[85%]">
        {/* Desktop Header - You can uncomment this if needed */}
        {/* <header className="hidden lg:block h-[7%] bg-gray-600 text-white p-4">
          <Header />
        </header> */}

        {/* Main Content Area */}
        <main className="flex-1 bg-gray-100 p-4 overflow-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
};

export default Layout;