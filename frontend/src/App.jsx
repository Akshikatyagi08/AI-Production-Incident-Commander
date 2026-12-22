import { useState, useEffect } from 'react'
import './App.css'
const API_BASE_URL = "https://ai-production-incident-commander.onrender.com"

// -----------------------------------
// SIDEBAR
// -----------------------------------

function Sidebar({ activePage, setActivePage }) {
  const pages = [
    ["Dashboard", "Dashboard"],
    ["Incidents", "Incidents"],
    ["AgentActivity", "Agent Activity"],
    ["IncidentMemory", "Incident Memory"]
  ]

  return (
    <aside className="sidebar">
      <h2 className="sidebar-logo">⚡ Incident Commander</h2>

      <nav className="sidebar-nav">
        {pages.map(([page, label]) => (
          <button
            key={page}
            className={`nav-item ${activePage === page ? "active" : ""}`}
            onClick={() => setActivePage(page)}
          >
            {label}
          </button>
        ))}
      </nav>
    </aside>
  )
}


// -----------------------------------
// INVESTIGATION TIMELINE
// -----------------------------------

function InvestigationTimeline({ isInvestigating, isCompleted }) {
  return (
    <section className="investigation-timeline">
      <h2>Investigation Timeline</h2>

      <div className="timeline-item">
        <span className="timeline-dot"></span>
        <p>Log Analyzer Agent analyzed application logs.</p>
      </div>

      <div className="timeline-item">
        <span className="timeline-dot"></span>
        <p>Root Cause Analysis Agent investigated errors.</p>
      </div>

      <div className="timeline-item">
        <span className="timeline-dot"></span>
        <p>Severity Assessment Agent evaluated incident impact.</p>
      </div>

      <div className="timeline-item">
        <span className="timeline-dot"></span>
        <p>Supervisor Agent coordinated the workflow.</p>
      </div>

      {isInvestigating && <p>Waiting for backend response...</p>}

      {isCompleted && (
        <p>Investigation completed successfully.</p>
      )}
    </section>
  )
}


// -----------------------------------
// INVESTIGATION REPORT
// -----------------------------------

function InvestigationReport({ report }) {
  if (!report) return null

  const logResult = report.log_analysis || {}
  const rcaResult = report.root_cause_analysis || {}
  const severityData = report.severity_assessment || {}

  const summary =
    logResult.incident_summary || "No incident summary available."

  const possibleRootCauses =
    rcaResult.possible_root_causes || []

  const confirmedFacts =
    rcaResult.confirmed_facts || []

  const recommendedChecks =
    rcaResult.recommended_checks || []

  const errorsFound =
    logResult.errors_found || []

  const debuggingSteps =
    logResult.debugging_steps || []

  return (
    <div className="recent-incidents">

      <h2>Actual Investigation Report</h2>

      <p>
        Results received from the Python multi-agent backend.
      </p>

      <div className="progress-section">
        <h3>Incident Summary</h3>
        <p>{summary}</p>
      </div>

      <div className="progress-section">
        <h3>Severity Assessment</h3>

        <h2>{severityData.severity || "Not available"}</h2>

        <p>Priority: {severityData.priority || "Not available"}</p>
        <p>Impact: {severityData.impact || "Not available"}</p>
        <p>Urgency: {severityData.urgency || "Not available"}</p>

        <p>
          <strong>Reasoning:</strong>{" "}
          {severityData.reasoning || "Not available"}
        </p>

        {severityData.limitations?.length > 0 && (
          <>
            <h3>Assessment Limitations</h3>

            {severityData.limitations.map((item, index) => (
              <p key={index}>• {item}</p>
            ))}
          </>
        )}
      </div>

      <div className="progress-section">
        <h3>Root Cause Analysis</h3>

        <p>
          <strong>Conclusion Status:</strong>{" "}
          {rcaResult.conclusion_status || "Not available"}
        </p>

        <h3>Possible Root Causes</h3>

        {possibleRootCauses.length > 0 ? (
          possibleRootCauses.map((cause, index) => (
            <p key={index}>• {cause}</p>
          ))
        ) : (
          <p>No possible root causes available.</p>
        )}

        <h3>Confirmed Facts</h3>

        {confirmedFacts.length > 0 ? (
          confirmedFacts.map((fact, index) => (
            <p key={index}>• {fact}</p>
          ))
        ) : (
          <p>No confirmed facts available.</p>
        )}
      </div>

      <div className="progress-section">
        <h3>Errors Detected</h3>

        {errorsFound.length > 0 ? (
          errorsFound.map((error, index) => (
            <p key={index}>• {error}</p>
          ))
        ) : (
          <p>No errors detected.</p>
        )}
      </div>

      <div className="progress-section">
        <h3>Recommended Checks</h3>

        {recommendedChecks.length > 0 ? (
          recommendedChecks.map((item, index) => (
            <p key={index}>• {item}</p>
          ))
        ) : (
          <p>No recommended checks available.</p>
        )}
      </div>

      <div className="progress-section">
        <h3>Debugging Steps</h3>

        {debuggingSteps.length > 0 ? (
          debuggingSteps.map((step, index) => (
            <p key={index}>• {step}</p>
          ))
        ) : (
          <p>No debugging steps available.</p>
        )}
      </div>

      <div className="progress-section">
        <h3>Complete Backend Response</h3>

        <pre style={{
          whiteSpace: "pre-wrap",
          overflowWrap: "anywhere",
          fontSize: "12px",
          color: "#60a5fa"
        }}>
          {JSON.stringify(report, null, 2)}
        </pre>
      </div>

    </div>
  )
}


// -----------------------------------
// DASHBOARD
// -----------------------------------

function Overview({
  isInvestigating,
  isCompleted,
  activeAgent,
  onRunInvestigation,
  investigationReport,
  apiError
}) {

  const totalAgents = 3

  const progress = Math.min(
    (activeAgent / totalAgents) * 100,
    100
  )

  const executionHistory =
    investigationReport?.execution_history || []

  const agentNames = [
    "Log Analyzer Agent",
    "Root Cause Analysis Agent",
    "Incident Severity Agent"
  ]

  const incidents = investigationReport
    ? [
        {
          title: "Production Incident",
          severity:
            investigationReport.severity_assessment?.severity ||
            "UNKNOWN",
          description:
            investigationReport.log_analysis?.incident_summary ||
            "No incident summary available.",
          status:
            investigationReport.status === "completed"
              ? "Investigated"
              : "Investigating",
          time: "Latest Investigation"
        }
      ]
    : []

  const totalIncidents = incidents.length

  const criticalIncidents = incidents.filter(
    incident => incident.severity === "CRITICAL"
  ).length

  const resolvedIncidents = incidents.filter(
    incident => incident.status === "Resolved"
  ).length

  return (
    <section className="overview">

      <div className="page-header">

        <div>
          <h1>Dashboard Overview</h1>

          <p>
            {isInvestigating
              ? "Actual AI agents are investigating your incident..."
              : isCompleted
                ? "Investigation completed successfully!"
                : "Monitor your AI agents during incident investigation."}
          </p>
        </div>

        <div className={
          isInvestigating
            ? "system-status investigating"
            : "system-status"
        }>
          <span className="status-dot"></span>

          {isInvestigating
            ? "Investigation In Progress"
            : isCompleted
              ? "Investigation Completed"
              : "All Systems Operational"}
        </div>

        <button
          className="run-investigation-btn"
          disabled={isInvestigating}
          onClick={onRunInvestigation}
        >
          {isInvestigating
            ? "⏳ Running Actual Investigation..."
            : "▶ Run Investigation"}
        </button>

      </div>


      {/* INVESTIGATION PROGRESS */}

      <div className="progress-section">

        <div className="progress-header">
          <h3>Investigation Progress</h3>
          <span>{Math.round(progress)}%</span>
        </div>

        <div className="progress-bar">
          <div
            className="progress-fill"
            style={{ width: `${progress}%` }}
          ></div>
        </div>

        <p>
          {isInvestigating
            ? "Waiting for the actual Python agents to finish..."
            : isCompleted
              ? "All agents completed successfully."
              : "Waiting for investigation to start."}
        </p>

      </div>


      {/* STATISTICS */}

      <div className="stats-container">

        <div className="stat-card">
          <p>Total Incidents</p>
          <h2>{totalIncidents}</h2>
        </div>

        <div className="stat-card">
          <p>Critical Incidents</p>
          <h2>{criticalIncidents}</h2>
        </div>

        <div className="stat-card">
          <p>Resolved</p>
          <h2>{resolvedIncidents}</h2>
        </div>

        <div className="stat-card">
          <p>Active AI Agents</p>
          <h2>{activeAgent} / {totalAgents}</h2>
        </div>

      </div>


      {/* RECENT INCIDENTS */}

      <div className="recent-incidents">

        <h2>Recent Incidents</h2>

        <p>Latest production incidents across your system.</p>

        {incidents.length > 0 ? (
          incidents.map((incident, index) => (

            <div className="incident-row" key={index}>

              <div className="incident-info">

                <span className={`severity ${incident.severity.toLowerCase()}`}>
                  {incident.severity}
                </span>

                <div className="incident-details">

                  <p className="incident-meta">
                    {incident.time}
                  </p>

                  <h3>{incident.title}</h3>

                  <p>{incident.description}</p>

                </div>

              </div>

              <span className="incident-status">
                {incident.status}
              </span>

            </div>

          ))
        ) : (
          <p className="no-results">
            No incidents investigated yet. Run an investigation to see results.
          </p>
        )}

      </div>


      {/* AGENT ACTIVITY */}

      <div className="agent-activity">

        <h2>Agent Activity</h2>

        <p>
          {isInvestigating
            ? "Actual investigation is running through FastAPI."
            : isCompleted
              ? "Actual backend investigation finished."
              : "Start an investigation to activate the agents."}
        </p>

        <div className="agent-grid">

          {agentNames.map((agent, index) => {

            const agentExecution = executionHistory.find(
              item => item.agent === agent
            )

            const status = agentExecution
              ? agentExecution.status === "success"
                ? "Completed"
                : agentExecution.status
              : "Idle"

            return (

              <div
                className={`agent-card ${
                  status === "Completed" ? "active" : ""
                }`}
                key={agent}
              >

                <div className="agent-card-header">

                  <h3>{agent}</h3>

                  <span className={`agent-badge ${
                    status.toLowerCase()
                  }`}>
                    {status}
                  </span>

                </div>

                <p>
                  {[
                    "Analyzes application logs and identifies errors.",
                    "Investigates errors and possible root causes.",
                    "Evaluates incident impact and assigns severity."
                  ][index]}
                </p>

              </div>

            )
          })}

        </div>

      </div>


      {/* TIMELINE */}

      {isInvestigating && (
        <InvestigationTimeline
          isInvestigating={isInvestigating}
          isCompleted={isCompleted}
        />
      )}


      {/* API ERROR */}

      {apiError && (
        <div className="progress-section">

          <h3>Investigation Error</h3>

          <p style={{ color: "#f87171" }}>
            {apiError}
          </p>

        </div>
      )}


      {/* INVESTIGATION REPORT */}

      {isCompleted && investigationReport && (
        <InvestigationReport report={investigationReport} />
      )}

    </section>
  )
}



// -----------------------------------
// INCIDENTS PAGE
// -----------------------------------

function IncidentsPage({ investigationReport, apiError }) {

  const [searchTerm, setSearchTerm] = useState("")
  const [selectedSeverity, setSelectedSeverity] = useState("All")
  const [selectedStatus, setSelectedStatus] = useState("All")

  // Get actual incident data from backend response

  const incidents = investigationReport
    ? [
        {
          id: "LATEST",
          title: "Latest Production Incident",

          severity:
            investigationReport.severity_assessment?.severity ||
            "UNKNOWN",

          description:
            investigationReport.log_analysis?.incident_summary ||
            "No incident summary available.",

          status:
            investigationReport.status === "completed"
              ? "Completed"
              : "Investigating"
        }
      ]
    : []

  // Search and filter incidents

  const filteredIncidents = incidents.filter(incident => {

    const matchesSearch =
      incident.id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      incident.title.toLowerCase().includes(searchTerm.toLowerCase())

    const matchesSeverity =
      selectedSeverity === "All" ||
      incident.severity === selectedSeverity

    const matchesStatus =
      selectedStatus === "All" ||
      incident.status === selectedStatus

    return matchesSearch && matchesSeverity && matchesStatus

  })

  return (

    <section className="overview">

      <div className="page-header">
        <div>
          <h1>Incidents</h1>
          <p>View and manage production incidents.</p>
        </div>
      </div>

      {apiError && (
        <p className="api-error">
          {apiError}
        </p>
      )}

      <div className="incident-search">

        <input
          type="text"
          placeholder="Search incidents by ID or title..."
          value={searchTerm}
          onChange={e => setSearchTerm(e.target.value)}
        />

      </div>

      <div className="severity-filter">

        <label>Filter by Severity:</label>

        <select
          value={selectedSeverity}
          onChange={e => setSelectedSeverity(e.target.value)}
        >
          <option value="All">All Severities</option>
          <option value="CRITICAL">Critical</option>
          <option value="HIGH">High</option>
          <option value="MEDIUM">Medium</option>
          <option value="LOW">Low</option>
        </select>

      </div>

      <div className="status-filter">

        <label>Filter by Status:</label>

        <select
          value={selectedStatus}
          onChange={e => setSelectedStatus(e.target.value)}
        >
          <option value="All">All Statuses</option>
          <option value="Completed">Completed</option>
          <option value="Investigating">Investigating</option>
        </select>

      </div>

      <button
        className="reset-filter-btn"
        onClick={() => {
          setSearchTerm("")
          setSelectedSeverity("All")
          setSelectedStatus("All")
        }}
      >
        Reset Filters
      </button>

      <div className="recent-incidents">

        <h2>All Incidents</h2>

        <p>Production incidents reported by your system.</p>

        {filteredIncidents.length > 0 ? (

          filteredIncidents.map(incident => (

            <div className="incident-row" key={incident.id}>

              <div className="incident-info">

                <span className={`severity ${incident.severity.toLowerCase()}`}>
                  {incident.severity}
                </span>

                <div className="incident-details">

                  <p className="incident-meta">{incident.id}</p>

                  <h3>{incident.title}</h3>

                  <p>{incident.description}</p>

                </div>

              </div>

              <span className="incident-status">
                {incident.status}
              </span>

            </div>

          ))

        ) : (

          <p className="no-results">
            {searchTerm || selectedSeverity !== "All" || selectedStatus !== "All"
              ? "No matching incidents found."
              : "No investigation data available. Run an investigation from the Dashboard first."}
          </p>

        )}

      </div>

    </section>

  )
}




// -----------------------------------
// AGENT ACTIVITY PAGE
// -----------------------------------

function AgentActivityPage({
  activeAgent,
  isInvestigating,
  isCompleted,
  investigationReport
}) {

  const agentNames = [
    "Log Analyzer Agent",
    "Root Cause Analysis Agent",
    "Incident Severity Agent"
  ]

  const agentDescriptions = [
    "Scans application logs, detects errors and collects evidence.",
    "Analyzes detected errors and identifies possible root causes.",
    "Evaluates incident impact and determines severity."
  ]

  // Get actual execution history from backend
  const executionHistory =
    investigationReport?.execution_history || []

  const totalAgents = agentNames.length

  const progress = Math.min(
    (activeAgent / totalAgents) * 100,
    100
  )

  // Calculate successful and failed agents
  const successfulAgents = executionHistory.filter(
    item => item.status === "success"
  ).length

  const failedAgents = executionHistory.filter(
    item => item.status !== "success"
  ).length

  return (

    <section className="overview">

      <div className="page-header">

        <div>
          <h1>Agent Activity</h1>
          <p>Monitor your AI agents and their execution history.</p>
        </div>

      </div>

      <div className="agent-activity">

        <h2>Available AI Agents</h2>

        {/* Investigation Progress */}

        <div className="progress-section">

          <div className="progress-header">

            <h3>Investigation Progress</h3>

            <span>{Math.round(progress)}%</span>

          </div>

          <div className="progress-bar">

            <div
              className="progress-fill"
              style={{ width: `${progress}%` }}
            ></div>

          </div>

          <p>
            {isInvestigating
              ? "Backend investigation is in progress..."
              : isCompleted
                ? "Investigation completed successfully!"
                : "Waiting for investigation to start."}
          </p>

        </div>


        {/* Execution Summary */}

        <div className="progress-section">

          <h3>Execution Summary</h3>

          <div className="performance-details">

            <div>
              <span>Total Agents</span>
              <h2>{totalAgents}</h2>
            </div>

            <div>
              <span>Successful</span>
              <h2>{successfulAgents}</h2>
            </div>

            <div>
              <span>Failed</span>
              <h2>{failedAgents}</h2>
            </div>

          </div>

        </div>


        {/* Individual Agent Cards */}

        <div className="agent-grid">

          {agentNames.map((agent, index) => {

            const agentExecution = executionHistory.find(
              item => item.agent === agent
            )

            const completed =
              agentExecution?.status === "success"

            const status = agentExecution
              ? completed
                ? "Completed"
                : agentExecution.status
              : "Idle"

            const attempts = agentExecution?.attempts || 0

            return (

              <div
                className={`agent-card ${completed ? "active" : ""}`}
                key={agent}
              >

                <div className="agent-card-header">

                  <h3>{agent}</h3>

                  <span
                    className={`agent-badge ${
                      status.toLowerCase()
                    }`}
                  >
                    {status}
                  </span>

                </div>

                <p>{agentDescriptions[index]}</p>

                <div className="agent-execution-details">

                  <p>
                    <strong>Execution Status:</strong> {status}
                  </p>

                  <p>
                    <strong>Attempts:</strong> {attempts}
                  </p>

                </div>

              </div>

            )

          })}

        </div>

        {!investigationReport && !isInvestigating && (
          <p className="no-results">
            Run an investigation to view actual agent execution details.
          </p>
        )}

      </div>

    </section>

  )

}



// -----------------------------------
// INCIDENT MEMORY PAGE
// -----------------------------------


function IncidentMemoryPage() {

  // Store historical incidents from backend
  const [historicalIncidents, setHistoricalIncidents] = useState([])

  // Search and filter states
  const [memorySearch, setMemorySearch] = useState("")
  const [memorySeverity, setMemorySeverity] = useState("All")

  // Loading and error states
  const [isLoading, setIsLoading] = useState(true)
  const [memoryError, setMemoryError] = useState("")


  // Fetch historical incidents from backend
  useEffect(() => {

    const fetchIncidentMemory = async () => {

      try {

        setIsLoading(true)
        setMemoryError("")

        const response = await fetch(
          `${API_BASE_URL}/incidents/memory`
        )

        if (!response.ok) {
          throw new Error("Unable to fetch incident memory.")
        }

        const data = await response.json()

        setHistoricalIncidents(data.incidents || [])

      } catch (error) {

        setMemoryError(error.message)

      } finally {

        setIsLoading(false)

      }

    }

    fetchIncidentMemory()

  }, [])


  // Calculate total incidents
  const totalHistoricalIncidents = historicalIncidents.length

  // Calculate severity distribution
  const lowSeverityCount = historicalIncidents.filter(
    incident => incident.severity === "LOW"
  ).length

  const mediumSeverityCount = historicalIncidents.filter(
    incident => incident.severity === "MEDIUM"
  ).length

  const highSeverityCount = historicalIncidents.filter(
    incident => incident.severity === "HIGH"
  ).length


  // Search and filter incidents
  const filteredHistoricalIncidents =
    historicalIncidents.filter(incident => {

      const searchValue = memorySearch.toLowerCase()

      const matchesSearch =
        (incident.incident_id || "").toLowerCase().includes(searchValue) ||
        (incident.incident_summary || "").toLowerCase().includes(searchValue)

      const matchesSeverity =
        memorySeverity === "All" ||
        incident.severity === memorySeverity

      return matchesSearch && matchesSeverity

    })


  // Reset search and filters
  const clearFilters = () => {

    setMemorySearch("")
    setMemorySeverity("All")

  }


  return (

    <section className="overview">

      <div className="page-header">

        <div>
          <h1>Incident Memory</h1>
          <p>Explore historical incidents and previous knowledge.</p>
        </div>

      </div>


      <div className="recent-incidents">

        <h2>Historical Knowledge</h2>


        {/* Search */}
        <div className="search-container">

          <input
            type="text"
            placeholder="Search by incident ID or summary..."
            value={memorySearch}
            onChange={e => setMemorySearch(e.target.value)}
          />

        </div>


        {/* Severity Filter */}
        <div className="severity-filter">

          <label htmlFor="memory-severity">
            Filter by Severity
          </label>

          <select
            id="memory-severity"
            value={memorySeverity}
            onChange={e => setMemorySeverity(e.target.value)}
          >

            <option value="All">All Severities</option>
            <option value="LOW">LOW</option>
            <option value="MEDIUM">MEDIUM</option>
            <option value="HIGH">HIGH</option>

          </select>

        </div>


        <button className="reset-btn" onClick={clearFilters}>
          Clear Search & Filters
        </button>


        {/* Total Historical Incidents */}
        <div className="progress-section">

          <h3>Total Historical Incidents</h3>

          <h2>{totalHistoricalIncidents}</h2>

          <p>Previously stored incidents in system memory.</p>

        </div>


        {/* Severity Distribution */}
        <div className="progress-section">

          <h3>Severity Distribution</h3>

          <div className="performance-details">

            <div>
              <span>LOW Severity</span>
              <h2>{lowSeverityCount}</h2>
            </div>

            <div>
              <span>MEDIUM Severity</span>
              <h2>{mediumSeverityCount}</h2>
            </div>

            <div>
              <span>HIGH Severity</span>
              <h2>{highSeverityCount}</h2>
            </div>

          </div>

        </div>


        <p>Previously stored incident information.</p>


        {/* Loading State */}
        {isLoading && (
          <p>Loading historical incidents...</p>
        )}


        {/* Error State */}
        {!isLoading && memoryError && (
          <p className="no-results">
            {memoryError}
          </p>
        )}


        {/* Historical Incident List */}
        {!isLoading && !memoryError && (

          <>

            {filteredHistoricalIncidents.map(incident => (

              <div
                className="incident-row"
                key={incident.incident_id}
              >

                <div className="incident-details">

                  <p className="incident-meta">
                    {incident.incident_id}
                  </p>

                  <h3>
                    {incident.incident_summary}
                  </h3>

                  <p>
                    Root Cause: {incident.root_cause || "Not available"}
                  </p>

                  <p>
                    Date: {incident.timestamp || "Not available"}
                  </p>

                </div>

                <span
                  className={`severity ${(incident.severity || "unknown").toLowerCase()}`}
                >
                  {incident.severity || "UNKNOWN"}
                </span>

              </div>

            ))}


            {filteredHistoricalIncidents.length === 0 && (

              <p className="no-results">
                No historical incidents found.
              </p>

            )}

          </>

        )}

      </div>

    </section>

  )
}




// -----------------------------------
// MAIN APP
// -----------------------------------

function App() {

  const [activePage, setActivePage] = useState("Dashboard")

  const [isInvestigating, setIsInvestigating] = useState(false)

  const [activeAgent, setActiveAgent] = useState(0)

  const [isCompleted, setIsCompleted] = useState(false)

  const [investigationReport, setInvestigationReport] = useState(null)

  const [apiError, setApiError] = useState("")


  // ACTUAL BACKEND API INTEGRATION

  const handleRunInvestigation = async () => {

    setIsInvestigating(true)

    setIsCompleted(false)

    setActiveAgent(0)

    setInvestigationReport(null)

    setApiError("")

    try {

      const response = await fetch(
        `${API_BASE_URL}/investigate`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          }
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail || "Investigation request failed."
        )
      }

      setInvestigationReport(data)

      setActiveAgent(
        data.execution_history?.length || 0
      )

      setIsCompleted(true)

    } catch (error) {

      console.error("Investigation API error:", error)

      setApiError(
        error.message ||
        "Could not connect to the backend. Check whether FastAPI is running."
      )

    } finally {

      setIsInvestigating(false)

    }

  }


  return (

    <div className="dashboard">

      <Sidebar
        activePage={activePage}
        setActivePage={setActivePage}
      />

      <main className="main-content">

        {activePage === "Dashboard" && (

          <Overview
            isInvestigating={isInvestigating}
            isCompleted={isCompleted}
            activeAgent={activeAgent}
            onRunInvestigation={handleRunInvestigation}
            investigationReport={investigationReport}
            apiError={apiError}
          />

        )}

        {activePage === "Incidents" && (
          <IncidentsPage
            investigationReport={investigationReport}
            apiError={apiError}
          />
        )}
        {activePage === "AgentActivity" && (

          <AgentActivityPage
            activeAgent={activeAgent}
            isInvestigating={isInvestigating}
            isCompleted={isCompleted}
            investigationReport={investigationReport}
          />

        )}

        {activePage === "IncidentMemory" && (
          <IncidentMemoryPage />
        )}

      </main>

    </div>

  )
}

export default App
