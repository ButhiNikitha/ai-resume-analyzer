import { FileSearch } from 'lucide-react'
import '../../styles/layout.css'

const currentYear = new Date().getFullYear()

function Footer() {

  return (
    <footer className="footer">
      <div className="footer-container">

        <div className="footer-main">

          <div className="footer-about">
            <a href="/#home" className="footer-brand">
              <FileSearch size={26} aria-hidden="true" />
              <span>AI Resume Analyzer</span>
            </a>

            <p>
              An AI-powered career assistant designed
              to help students and job seekers improve
              their resume and job compatibility.
            </p>
          </div>

          <div className="footer-section">
            <h3>Quick Links</h3>

            <a href="/#home">Home</a>
            <a href="/#features">Features</a>
            <a href="/#get-started">Get Started</a>
          </div>

          <div className="footer-section">
            <h3>Technology Stack</h3>

            <span>React.js</span>
            <span>Python Flask</span>
            <span>MySQL</span>
            <span>Artificial Intelligence and NLP</span>
          </div>

        </div>

        <div className="footer-bottom">
          <p>
            &copy; {currentYear} AI Resume Analyzer.
            All rights reserved.
          </p>

          <p>Built as a Full-Stack AI Portfolio Project.</p>
        </div>

      </div>
    </footer>
  )
}

export default Footer
