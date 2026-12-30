import {
  FileSearch,
  FileText,
  Target,
  ChartColumn,
  Lightbulb,
  Upload,
  ClipboardList,
  Sparkles,
  ArrowRight,
  CheckCircle
} from 'lucide-react'

import Button from '../components/common/Button'
import FeatureCard from '../components/common/FeatureCard'
import '../styles/home.css'

const features = [
  {
    icon: <FileText size={26} />,
    title: 'Resume Analysis',
    description:
      'Extract important information, technical skills, education and experience from your resume.'
  },
  {
    icon: <Target size={26} />,
    title: 'Job Matching',
    description:
      'Compare your resume with job descriptions and understand your compatibility score.'
  },
  {
    icon: <ChartColumn size={26} />,
    title: 'Skill Gap Analysis',
    description:
      'Identify missing skills and discover areas that need improvement for your target role.'
  },
  {
    icon: <Lightbulb size={26} />,
    title: 'Smart Recommendations',
    description:
      'Receive personalized suggestions to strengthen your resume and develop relevant skills.'
  }
]

const steps = [
  {
    icon: <Upload size={30} />,
    title: 'Upload Your Resume',
    description:
      'Upload your resume in PDF or DOCX format.'
  },
  {
    icon: <ClipboardList size={30} />,
    title: 'Enter Job Description',
    description:
      'Provide the requirements of your target job.'
  },
  {
    icon: <Sparkles size={30} />,
    title: 'Get AI Insights',
    description:
      'Discover your compatibility score, skill gaps and recommendations.'
  }
]

function Home() {
  return (
    <>
      <section id="home" className="hero">
        <div className="hero-container">

          <div className="hero-badge">
            <Sparkles size={16} aria-hidden="true" />
            AI-POWERED CAREER ASSISTANT
          </div>

          <h1>
            See How Your Resume Fits
            <span>Your Target Job</span>
          </h1>

          <p className="hero-description">
            Analyze your resume, compare it with job
            descriptions, identify missing skills,
            and discover personalized recommendations
            to improve your career opportunities.
          </p>

          <div className="hero-actions">
            <Button href="/#how-it-works">
              <FileSearch size={20} aria-hidden="true" />
              See How It Works
              <ArrowRight size={18} aria-hidden="true" />
            </Button>

            <Button href="/#features" variant="secondary">
              Explore Features
            </Button>
          </div>

          <div className="hero-benefits">
            {[
              'PDF and DOCX Support',
              'Skill Gap Analysis',
              'Personalized Insights'
            ].map((benefit) => (
              <span key={benefit}>
                <CheckCircle size={17} aria-hidden="true" />
                {benefit}
              </span>
            ))}
          </div>

        </div>
      </section>

      <section id="features" className="features-section">
        <div className="section-container">

          <div className="section-heading">
            <span className="section-label">FEATURES</span>
            <h2>Powerful Features for Your Career</h2>
            <p>
              Discover tools designed to help you understand
              and improve your resume.
            </p>
          </div>

          <div className="features-grid">
            {features.map((feature) => (
              <FeatureCard
                key={feature.title}
                icon={feature.icon}
                title={feature.title}
                description={feature.description}
              />
            ))}
          </div>

        </div>
      </section>

      <section id="how-it-works" className="how-it-works">
        <div className="section-container">

          <div className="section-heading">
            <span className="section-label">SIMPLE PROCESS</span>
            <h2>How It Works</h2>
            <p>
              Improve your resume in three simple steps.
            </p>
          </div>

          <div className="steps-grid">
            {steps.map((step, index) => (
              <article className="step-card" key={step.title}>

                <div className="step-icon" aria-hidden="true">
                  {step.icon}
                </div>

                <span className="step-number">
                  STEP {index + 1}
                </span>

                <h3>{step.title}</h3>
                <p>{step.description}</p>

              </article>
            ))}
          </div>

        </div>
      </section>

      <section id="get-started" className="cta-section">
        <div className="cta-container">

          <h2>Ready to Improve Your Resume?</h2>

          <p>
            Take the next step toward your career goals
            with AI-powered resume analysis.
          </p>

          <Button href="/#features" variant="secondary">
            Explore Our Features
            <ArrowRight size={18} aria-hidden="true" />
          </Button>

          <p className="development-note">
            Resume analysis functionality is currently
            under development.
          </p>

        </div>
      </section>
    </>
  )
}

export default Home
