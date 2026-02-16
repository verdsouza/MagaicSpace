// import { useEffect, useState } from 'react'

// export default function EmbedApp() {
//   const [isClient, setIsClient] = useState(false)

//   useEffect(() => {
//     setIsClient(true)
//     // Initialize Google Ads
//     if (window.adsbygoogle) {
//       window.adsbygoogle.push({})
//     }
//   }, [])

//   return (
//     <section id="app" className="app-section">
//       <div className="container">
//         <h2 style={{textAlign: 'center', fontSize: '2.5rem', marginBottom: '2rem'}}>
//           Try MagaicSpace Media Processor Pro Free
//         </h2>
        
//         {/* Ad Space before app */}
//         <div className="ad-container">
//           <ins className="adsbygoogle"
//             style={{display: 'block'}}
//             data-ad-client="ca-pub-XXXXXXXXXXXXXXX"
//             data-ad-slot="1122334455"
//             data-ad-format="auto"
//             data-full-width-responsive="true"></ins>
//         </div>

//         {/* Embedded Hugging Face App - Only render on client side */}
//         {isClient && (
//           <div className="embed-container">
//             <iframe 
//               src="https://ronnav13-magaicspace.hf.space"
//               title="Media Processor Pro - AI Image and Video Processing Tool"
//               loading="lazy"
//             />
//           </div>
//         )}

//         {/* Ad Space after app */}
//         <div className="ad-container">
//           <ins className="adsbygoogle"
//             style={{display: 'block'}}
//             data-ad-client="ca-pub-XXXXXXXXXXXXXXX"
//             data-ad-slot="5566778899"
//             data-ad-format="auto"
//             data-full-width-responsive="true"></ins>
//         </div>
//       </div>
//     </section>
//   )
// }







import { useEffect, useState } from 'react'

export default function EmbedApp() {
  const [isMounted, setIsMounted] = useState(false)

  useEffect(() => {
    setIsMounted(true)
    // Initialize Google Ads
    if (window.adsbygoogle) {
      window.adsbygoogle.push({})
    }
  }, [])

  if (!isMounted) {
    return (
      <section id="app" className="app-section">
        <div className="container">
          <div style={{textAlign: 'center', padding: '40px'}}>
            <p>Loading MagaicSpace Media Processor...</p>
          </div>
        </div>
      </section>
    )
  }

  return (
    <section id="app" className="app-section">
      <div className="container">
        <h2 style={{textAlign: 'center', fontSize: '2.5rem', marginBottom: '2rem'}}>
          Try MagaicSpace Media Processor Pro
        </h2>
        
        {/* Ad Space before app */}
        <div className="ad-container">
          <ins className="adsbygoogle"
            style={{display: 'block'}}
            data-ad-client="ca-pub-4001840989688456"
            data-ad-slot="1122334455"
            data-ad-format="auto"
            data-full-width-responsive="true"></ins>
        </div>

        {/* Embedded Hugging Face App - FIXED URL */}
        <div className="embed-container">
          <iframe 
            src="https://ronnav13-magaicspace.hf.space?__theme=light"
            title="MagaicSpace Media Processor Pro - AI Image and Video Processing Tool"
            loading="lazy"
          />
        </div>

        {/* Ad Space after app */}
        <div className="ad-container">
          <ins className="adsbygoogle"
            style={{display: 'block'}}
            data-ad-client="ca-pub-4001840989688456"
            data-ad-slot="5566778899"
            data-ad-format="auto"
            data-full-width-responsive="true"></ins>
        </div>
      </div>
    </section>
  )
}