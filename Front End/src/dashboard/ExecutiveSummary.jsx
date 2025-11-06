
import React from 'react';

const ExecutiveSummary = ({ fullResult }) => {
  // Function to parse and format the executive summary
  const formatExecutiveSummary = (rawSummary) => {
    if (!rawSummary) return null;
    
    // Create sections based on markdown headers and emoji indicators
    const sections = [];
    
    // Extract the title
    const titleMatch = rawSummary.match(/### Executive Summary: (.*?)(?=\n)/);
    const title = titleMatch ? titleMatch[1] : "Investment Evaluation";
    
    // Split the content by section headers (indicated by ####)
    const sectionRegex = /#### (🔍|🚀|📈|📊) (.*?)(?=\n)/g;
    const sectionMatches = [...rawSummary.matchAll(sectionRegex)];
    
    sectionMatches.forEach((match, index) => {
      const emoji = match[1];
      const sectionTitle = match[2];
      
      // Get content until next section or end
      const startPos = match.index + match[0].length + 1;
      const endPos = index < sectionMatches.length - 1 
        ? sectionMatches[index + 1].index 
        : rawSummary.indexOf("#### Final Recommendation", startPos);
      
      let content = rawSummary.substring(startPos, endPos > 0 ? endPos : undefined).trim();
      
      // Parse bullet points with sub-sections
      const bulletPoints = [];
      
      // This regex handles various formats of subsection headers like:
      // "**Problem Overview:**", "**Validation & Supporting Data:**", "****Conclusion:****"
      // The key is to match any number of * characters followed by text and a colon
      const subsectionRegex = /\*+([^:*]+):\*+/g;
      let lastIndex = 0;
      let subsectionMatch;
      let currentSubsection = null;
      
      // Find all subsection positions
      const subsections = [];
      while ((subsectionMatch = subsectionRegex.exec(content)) !== null) {
        subsections.push({
          title: subsectionMatch[1].trim(),
          startIndex: subsectionMatch.index,
          endIndex: subsectionMatch.index + subsectionMatch[0].length
        });
      }
      
      // Process each subsection
      for (let i = 0; i < subsections.length; i++) {
        const currentSection = subsections[i];
        const nextSection = subsections[i + 1];
        
        // Get the content between this subsection header and the next one (or the end)
        const subsectionStartPos = currentSection.endIndex;
        const subsectionEndPos = nextSection ? nextSection.startIndex : content.length;
        const subsectionContent = content.substring(subsectionStartPos, subsectionEndPos).trim();
        
        // Process bullet points within the subsection
        const bulletItems = [];
        const bulletRegex = /- (.*?)(?=\n-|$)/gs;
        const bulletMatches = [...subsectionContent.matchAll(bulletRegex)];
        
        if (bulletMatches.length > 0) {
          bulletMatches.forEach(bulletMatch => {
            bulletItems.push(bulletMatch[1].trim());
          });
        } else {
          // If there are no clear bullet points, add the whole content
          bulletItems.push(subsectionContent);
        }
        
        bulletPoints.push({
          title: currentSection.title,
          content: bulletItems
        });
      }
      
      // If no subsections were found, try to extract simple bullet points
      if (bulletPoints.length === 0) {
        const bulletRegex = /- (.*?)(?=\n-|$)/gs;
        const bulletMatches = [...content.matchAll(bulletRegex)];
        
        if (bulletMatches.length > 0) {
          bulletMatches.forEach(bulletMatch => {
            bulletPoints.push({
              title: 'Item',
              content: [bulletMatch[1].trim()]
            });
          });
        } else {
          // If no structured format found, add as general content
          bulletPoints.push({
            title: 'Overview',
            content: [content]
          });
        }
      }
      
      sections.push({
        emoji,
        title: sectionTitle,
        bulletPoints
      });
    });
    
    // Extract Final Recommendation
    const finalRecIndex = rawSummary.indexOf("#### Final Recommendation");
    const startupInfoIndex = rawSummary.indexOf("### Startup Information");
    
    let finalRecommendation = null;
    if (finalRecIndex !== -1) {
      const finalRecText = rawSummary.substring(
        finalRecIndex + "#### Final Recommendation".length, 
        startupInfoIndex !== -1 ? startupInfoIndex : undefined
      ).trim();
      
      // Parse the final recommendation using the same subsection logic
      const recSubsections = [];
      const subsectionRegex = /\*+([^:*]+):\*+/g;
      let subsectionMatch;
      
      // Find all subsection positions in the final recommendation
      while ((subsectionMatch = subsectionRegex.exec(finalRecText)) !== null) {
        recSubsections.push({
          title: subsectionMatch[1].trim(),
          startIndex: subsectionMatch.index,
          endIndex: subsectionMatch.index + subsectionMatch[0].length
        });
      }
      
      // Process each final recommendation subsection
      const recommendationSections = [];
      for (let i = 0; i < recSubsections.length; i++) {
        const currentSection = recSubsections[i];
        const nextSection = recSubsections[i + 1];
        
        // Get the content between this subsection header and the next one (or the end)
        const subsectionStartPos = currentSection.endIndex;
        const subsectionEndPos = nextSection ? nextSection.startIndex : finalRecText.length;
        const subsectionContent = finalRecText.substring(subsectionStartPos, subsectionEndPos).trim();
        
        // Process bullet points or numbered items within the subsection
        const items = [];
        // Try to match numbered list items (1. item text)
        const numberedRegex = /\d+\.\s+(.*?)(?=\n\d+\.|$)/gs;
        const numberedMatches = [...subsectionContent.matchAll(numberedRegex)];
        
        if (numberedMatches.length > 0) {
          numberedMatches.forEach(match => {
            items.push(match[1].trim());
          });
        } else {
          // Try to match bullet points
          const bulletRegex = /- (.*?)(?=\n-|$)/gs;
          const bulletMatches = [...subsectionContent.matchAll(bulletRegex)];
          
          if (bulletMatches.length > 0) {
            bulletMatches.forEach(match => {
              items.push(match[1].trim());
            });
          } else {
            // If no structured format found, add the whole content
            items.push(subsectionContent);
          }
        }
        
        recommendationSections.push({
          title: currentSection.title,
          content: items,
          isNumbered: numberedMatches.length > 0
        });
      }
      
      // If no subsections found, use the whole text
      if (recommendationSections.length === 0) {
        recommendationSections.push({
          title: "Summary",
          content: [finalRecText],
          isNumbered: false
        });
      }
      
      finalRecommendation = recommendationSections;
    }
    
    // Extract Startup Information
    let startupInfo = [];
    if (startupInfoIndex !== -1) {
      const startupInfoText = rawSummary.substring(startupInfoIndex);
      const infoRegex = /- \*\*(.*?):\*\* (.*?)(?=\n- \*\*|$)/g;
      const infoMatches = [...startupInfoText.matchAll(infoRegex)];
      
      infoMatches.forEach(match => {
        startupInfo.push({
          label: match[1],
          value: match[2].trim()
        });
      });
    }
    
    return {
      title,
      sections,
      finalRecommendation,
      startupInfo
    };
  };
  
  const formattedSummary = formatExecutiveSummary(fullResult.executive_summary);
  
  if (!formattedSummary) return <div>No summary data available</div>;
  
  return (
    <div className="mb-8 border border-gray-200 rounded-lg p-4 bg-gray-50">
      <h2 className="text-xl font-semibold mb-2">Executive Summary</h2>
      <div className="prose max-w-none">
        <h3 className="font-bold text-lg mb-4">{formattedSummary.title}</h3>
        
        {formattedSummary.sections.map((section, index) => (
          <div key={index} className="mb-4">
            <h4 className="font-bold">{section.emoji} {section.title}</h4>
            
            {section.bulletPoints.map((subsection, subsectionIndex) => (
              <div key={subsectionIndex} className="mb-3 pl-4">
                <div className="font-semibold">{subsection.title}:</div>
                <ul className="list-disc pl-6">
                  {Array.isArray(subsection.content) ? (
                    subsection.content.map((item, itemIndex) => (
                      <li key={itemIndex}>{item}</li>
                    ))
                  ) : (
                    <li>{subsection.content}</li>
                  )}
                </ul>
              </div>
            ))}
          </div>
        ))}
        
        {formattedSummary.finalRecommendation && (
          <div className="mb-4">
            <h4 className="font-bold">Final Recommendation</h4>
            
            {formattedSummary.finalRecommendation.map((recSection, recIndex) => (
              <div key={recIndex} className="mb-3 pl-4">
                <div className="font-semibold">{recSection.title}:</div>
                {recSection.isNumbered ? (
                  <ol className="list-decimal pl-6">
                    {recSection.content.map((item, itemIndex) => (
                      <li key={itemIndex}>{item}</li>
                    ))}
                  </ol>
                ) : (
                  <ul className="list-disc pl-6">
                    {recSection.content.map((item, itemIndex) => (
                      <li key={itemIndex}>{item}</li>
                    ))}
                  </ul>
                )}
              </div>
            ))}
          </div>
        )}
        
        {formattedSummary.startupInfo.length > 0 && (
          <div>
            <h4 className="font-bold">Startup Information</h4>
            <ul className="list-disc pl-6">
              {formattedSummary.startupInfo.map((info, infoIndex) => (
                <li key={infoIndex}>
                  <span className="font-bold">{info.label}:</span> {info.value}
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
};

export default ExecutiveSummary;