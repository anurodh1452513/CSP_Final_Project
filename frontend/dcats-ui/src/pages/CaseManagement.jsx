import React, { useState, useEffect, useContext, useCallback } from "react";
import { Add, Search, ArrowDropDown, Close } from '@mui/icons-material';
import { Box } from '@mui/material';
import { getCases, createCase, updateCase, createCaseNote } from "../services/api";
import { toast } from 'react-toastify';
import EmptyState from '../components/EmptyState';
import CasesSkeleton from "../components/skeletons/CasesSkeleton";
import { GlowingSignal } from "../components/AnimatedIcons";
import { useOptimisticList } from "../hooks/useOptimisticUpdate";
import { AuthContext } from '../context/AuthContext';
import { ThemeContext } from '../context/ThemeContext';

// Case Management Page Color Palette - Rose/Pink Theme (Investigation & Tracking)
const casePageColors = {
  primary: '#EC4899',      // Pink
  secondary: '#F43F5E',    // Rose
  accent: '#FB7185',       // Light Rose
  highlight: '#BE185D',    // Deep Pink
  border: '#EC4899',       // Pink border
  bg: 'linear-gradient(135deg, rgba(236, 72, 153, 0.1), rgba(244, 63, 94, 0.05))',
  cardBorder: '2px solid #EC4899',
  success: '#10B981',
  error: '#EF4444',
  warning: '#F59E0B'
};


const CaseManagement = () => {
  const [loading, setLoading] = useState(true);
  const [actualCases, setActualCases] = useState([]);
  const { list: cases, updateItem: optimisticUpdateCase, addItem: optimisticAddCase } = useOptimisticList(actualCases);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [newCase, setNewCase] = useState({
    title: "",
    description: "",
    priority: "Medium"
  });
  const [selectedCase, setSelectedCase] = useState(null);
  const [statusFilter, setStatusFilter] = useState("All Statuses");
  const [searchTerm, setSearchTerm] = useState("");
  const [noteContent, setNoteContent] = useState("");
  const [addingNote, setAddingNote] = useState(false);
  const { user } = useContext(AuthContext);
  const { darkMode } = useContext(ThemeContext);

  const fetchCases = useCallback(async () => {
    try {
      setLoading(true);
      const res = await getCases();
      setActualCases(res.data || []);
    } catch (err) {
      setActualCases([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchCases();
  }, [fetchCases]);

  const handleCreateCase = async () => {
    try {
      if (!newCase.title) return toast.warning("Case Title is required");

      // Optimistic update: add new case to UI immediately
      const optimisticCase = {
        id: Date.now(),
        title: newCase.title,
        description: newCase.description,
        priority: newCase.priority,
        status: "Open",
        createdAt: new Date().toISOString(),
        investigator: user?.username || "Authorized Investigator"
      };

      await optimisticAddCase(
        () => createCase({
          title: newCase.title,
          description: newCase.description,
          priority: newCase.priority,
          status: "Open"
        }),
        optimisticCase
      );

      setShowCreateModal(false);
      setNewCase({ title: "", description: "", priority: "Medium" });
      toast.success("Case created effectively.");
      fetchCases();
    } catch (err) {
      toast.error("Error creating case");
    }
  };

  const handleUpdateStatus = async (caseId, newStatus) => {
    try {
      // Optimistic update: change status immediately
      await optimisticUpdateCase(
        () => updateCase(caseId, { status: newStatus }),
        caseId,
        { status: newStatus }
      );

      toast.success(`Case status updated to ${newStatus}`);

      // Update selected case view
      if (selectedCase && (selectedCase.id === caseId || selectedCase._id === caseId)) {
        setSelectedCase({ ...selectedCase, status: newStatus });
      }

      // Sync with server in background
      fetchCases();
    } catch (err) {
      toast.error("Error updating case status");
    }
  };

  const handleAddNote = async () => {
    if (!noteContent.trim()) return;
    try {
      setAddingNote(true);

      // Optimistic note addition
      const optimisticNote = {
        id: Date.now(),
        content: noteContent,
        created_at: new Date().toISOString(),
        author_name: user?.username || "You"
      };

      // Add note optimistically to selected case
      const updatedCase = {
        ...selectedCase,
        notes: [...(selectedCase.notes || []), optimisticNote]
      };
      setSelectedCase(updatedCase);
      setNoteContent("");

      // Make API call
      await createCaseNote({
        case: selectedCase.id || selectedCase._id,
        content: noteContent
      });

      toast.success("Note added effectively.");

      // Sync with server
      const updatedCaseList = await getCases();
      const freshCase = updatedCaseList.data.find(c => (c.id || c._id) === (selectedCase.id || selectedCase._id));
      if (freshCase) setSelectedCase(freshCase);
    } catch (err) {
      console.error("Failed to add note:", err);
      toast.error("Error adding note");
    } finally {
      setAddingNote(false);
    }
  };

  return (
    <div className="case-management-container" style={{
      padding: '2rem',
      background: 'var(--bg-body)',
      minHeight: '100vh',
      color: 'var(--text-primary)'
    }}>

      {/* Header */}
      <div className="page-header" style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'flex-end',
        marginBottom: '3rem',
        borderBottom: `1px solid var(--divider)`,
        paddingBottom: '2rem'
      }}>
        <div>
          <h1 style={{
            fontSize: '2.5rem',
            fontWeight: 700,
            color: 'var(--text-primary)',
            marginBottom: '0.5rem',
            letterSpacing: '-0.02em',
            textShadow: darkMode ? '0 0 30px rgba(6, 182, 212, 0.2)' : 'none'
          }}>Case <span style={{ background: 'var(--grad-primary)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>Management</span></h1>
          <p style={{ color: '#94A3B8', fontSize: '1.2rem', fontWeight: 500, display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span style={{ width: 8, height: 8, borderRadius: '50%', background: casePageColors.primary, boxShadow: darkMode ? `0 0 10px ${casePageColors.primary}` : 'none' }}></span>
            Track and manage advanced investigation cases through neural archives
          </p>
        </div>
        <button
          onClick={() => setShowCreateModal(true)}
          style={{
            background: `linear-gradient(135deg, ${casePageColors.primary} 0%, ${casePageColors.secondary} 100%)`,
            color: 'white',
            border: 'none',
            padding: '12px 28px',
            borderRadius: '16px',
            fontWeight: 600,
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            cursor: 'pointer',
            boxShadow: `0 8px 20px ${casePageColors.primary}50`,
            transition: 'all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275)',
            textTransform: 'capitalize',
            letterSpacing: '0.01em'
          }}
          className="hover-card"
          onMouseEnter={(e) => e.currentTarget.style.transform = 'scale(1.05)'}
          onMouseLeave={(e) => e.currentTarget.style.transform = 'scale(1)'}
        >
          <Add sx={{ fontSize: 24 }} /> Initiate Forensic Case
        </button>
      </div>

      {/* Main Card */}
      <div style={{
        background: 'var(--card-bg)',
        borderRadius: '24px',
        border: `1px solid var(--border-color)`,
        overflow: 'hidden',
        backdropFilter: 'blur(20px)',
        boxShadow: 'var(--shadow-lg)'
      }}>

        {/* Filter Bar */}
        <div className="filter-bar" style={{
          padding: '1.5rem', borderBottom: `1px solid var(--divider)`,
          display: 'flex', gap: '1rem', flexWrap: 'wrap'
        }}>
          <div className="search-input" style={{ flex: 1, position: 'relative' }}>
            <Search sx={{ position: 'absolute', left: '16px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-secondary)' }} />
            <input
              type="text"
              placeholder="Search cases..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              style={{
                width: '100%', padding: '12px 16px 12px 48px', borderRadius: '8px', border: `1px solid var(--border-color)`,
                fontSize: '0.95rem', outline: 'none', color: 'var(--text-primary)', background: 'var(--background-paper)'
              }}
            />
          </div>
          <div className="filter-dropdown" style={{ minWidth: '200px', position: 'relative' }}>
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              style={{
                width: '100%', padding: '12px 16px', borderRadius: '8px', border: `1px solid var(--border-color)`,
                fontSize: '0.95rem', outline: 'none', color: 'var(--text-primary)', appearance: 'none', background: 'var(--background-paper)', cursor: 'pointer'
              }}
            >
              <option>All Statuses</option>
              <option>Open</option>
              <option>In Progress</option>
              <option>Closed</option>
            </select>
            <ArrowDropDown sx={{ position: 'absolute', right: '16px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-secondary)', pointerEvents: 'none' }} />
          </div>
        </div>

        {/* Content Area */}
        <section className="case-content">
          {loading ? (
            <Box sx={{ p: 4 }}>
              <CasesSkeleton />
            </Box>
          ) : cases && cases.length > 0 ? (
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                <thead style={{ background: 'var(--background-paper)' }}>
                  <tr>
                    <th style={{ padding: '16px', textAlign: 'left', color: 'var(--text-secondary)', fontWeight: 600, borderBottom: `1px solid var(--divider)` }}>Case Title</th>
                    <th style={{ padding: '16px', textAlign: 'left', color: 'var(--text-secondary)', fontWeight: 600, borderBottom: `1px solid var(--divider)` }}>Investigator</th>
                    <th style={{ padding: '16px', textAlign: 'left', color: 'var(--text-secondary)', fontWeight: 600, borderBottom: `1px solid var(--divider)` }}>Date Opened</th>
                    <th style={{ padding: '16px', textAlign: 'left', color: 'var(--text-secondary)', fontWeight: 600, borderBottom: `1px solid var(--divider)` }}>Status</th>
                    <th style={{ padding: '16px', textAlign: 'left', color: 'var(--text-secondary)', fontWeight: 600, borderBottom: `1px solid var(--divider)` }}>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {(cases.length > 0 ? cases : actualCases)
                    .filter(c => statusFilter === "All Statuses" || c.status === statusFilter)
                    .filter(c => !searchTerm || c.title.toLowerCase().includes(searchTerm.toLowerCase()) || (c.description && c.description.toLowerCase().includes(searchTerm.toLowerCase())))
                    .map(c => (
                      <tr key={c.id || c._id} style={{ borderBottom: `1px solid var(--divider)`, transition: 'background 0.2s' }}>
                        <td style={{ padding: '16px', color: 'var(--text-primary)', fontWeight: 600 }}>{c.title}</td>
                        <td style={{ padding: '16px', color: 'var(--text-secondary)' }}>{c.investigator || "Admin User"}</td>
                        <td style={{ padding: '16px', color: 'var(--text-secondary)' }}>{c.date || new Date(c.createdAt).toLocaleDateString()}</td>
                        <td style={{ padding: '16px' }}>
                          <span style={{
                            padding: '4px 10px', borderRadius: '8px', fontSize: '0.75rem', fontWeight: 800,
                            background: c.status === 'Open' ? 'var(--success-bg)' : (c.status === 'In Progress' ? 'var(--warning-bg)' : 'var(--divider)'),
                            color: c.status === 'Open' ? 'var(--success)' : (c.status === 'In Progress' ? 'var(--warning)' : 'var(--text-muted)'),
                            textTransform: 'uppercase',
                            letterSpacing: '0.5px'
                          }}>
                            {c.status}
                          </span>
                        </td>
                        <td style={{ padding: '16px' }}>
                          <button
                            onClick={() => setSelectedCase(c)}
                            style={{ background: 'transparent', border: 'none', color: 'var(--primary-color)', fontWeight: 700, cursor: 'pointer' }}
                          >
                            View Details
                          </button>
                        </td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          ) : (
            <EmptyState
              title="No Cases Found"
              description="You haven't created any investigation cases yet. Create your first case to start tracking forensic evidence."
              actionText="Create Case"
              onAction={() => setShowCreateModal(true)}
            />
          )}
        </section>
      </div>

      {/* Case Details Modal */}
      {selectedCase && (
        <div style={{
          position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
          background: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center',
          zIndex: 1000, backdropFilter: 'blur(4px)'
        }}>
          <div style={{
            background: 'var(--background-paper)', width: '90%', maxWidth: '600px', borderRadius: '24px', padding: '2.5rem',
            boxShadow: 'var(--shadow-lg)', maxHeight: '90vh', overflowY: 'auto', border: `1px solid var(--border-color)`, color: 'var(--text-primary)'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', marginBottom: '1.5rem' }}>
              <div>
                <h2 style={{ fontSize: '1.75rem', fontWeight: 700, color: 'var(--primary-color)', margin: 0 }}>{selectedCase.title}</h2>
                <p style={{ color: 'var(--text-secondary)', marginTop: '0.5rem' }}>Case ID: {selectedCase.id || selectedCase._id}</p>
              </div>
              <button onClick={() => setSelectedCase(null)} style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: '#637381' }}>
                <Close />
              </button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', marginBottom: '2rem' }}>
              <div>
                <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 600, color: '#94A3B8', fontSize: '0.85rem', textTransform: 'uppercase' }}>Status</label>
                <select
                  value={selectedCase.status}
                  onChange={(e) => handleUpdateStatus(selectedCase.id || selectedCase._id, e.target.value)}
                  style={{
                    width: '100%', padding: '10px 12px', borderRadius: '10px', border: `1px solid var(--border-color)`,
                    fontSize: '0.95rem', outline: 'none', color: 'var(--text-primary)', appearance: 'none', background: 'var(--background-paper)', cursor: 'pointer'
                  }}
                >
                  <option value="Open">Open</option>
                  <option value="In Progress">In Progress</option>
                  <option value="Closed">Closed</option>
                </select>
              </div>
              <div>
                <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 600, color: '#637381', fontSize: '0.85rem', textTransform: 'uppercase' }}>Priority</label>
                <div style={{
                  padding: '10px 12px', borderRadius: '10px', background: 'var(--background-paper)', color: 'var(--text-primary)', fontSize: '0.95rem', fontWeight: 600, border: `1px solid var(--border-color)`
                }}>
                  {selectedCase.priority}
                </div>
              </div>
            </div>

            <div style={{ marginBottom: '2rem' }}>
              <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: 600, color: '#637381', fontSize: '0.85rem', textTransform: 'uppercase' }}>Description</label>
              <div style={{
                padding: '1.5rem', borderRadius: '12px', background: 'var(--card-hover)', color: 'var(--text-primary)', fontSize: '1rem', lineHeight: 1.6, border: `1px solid var(--border-color)`
              }}>
                {selectedCase.description || "No description provided for this investigation case."}
              </div>
            </div>

            {/* NEW: INVESTIGATION TIMELINE VISUALIZATION */}
            <div style={{ borderTop: `1px solid var(--border-color)`, paddingTop: '1.5rem', marginBottom: '1.5rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
                <label style={{ fontWeight: 700, color: 'var(--primary-color)', fontSize: '0.9rem', letterSpacing: '0.05em' }}>Investigation Timeline</label>
                <GlowingSignal size={16} />
              </div>

              <div style={{ position: 'relative', paddingLeft: '30px', display: 'flex', flexDirection: 'column', gap: '2rem' }}>
                {/* Timeline Axis */}
                <div style={{ position: 'absolute', left: '11px', top: '5px', bottom: '5px', width: '2px', background: 'linear-gradient(to bottom, var(--primary-color), var(--primary-faded))' }} />

                {/* Origin Point */}
                <div className="timeline-node" style={{ position: 'relative' }}>
                  <div style={{ position: 'absolute', left: '-25px', top: '0', width: '12px', height: '12px', borderRadius: '50%', background: 'var(--primary-color)', border: '4px solid var(--background-paper)', boxShadow: '0 0 10px var(--primary-color)' }} />
                  <div style={{ background: 'var(--primary-faded)', padding: '1rem', borderRadius: '12px', border: '1px solid var(--primary-color)' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                      <span style={{ fontWeight: 700, fontSize: '0.8rem', color: 'var(--primary-color)' }}>Case Origin</span>
                      <span style={{ fontSize: '0.7rem', color: 'var(--text-secondary)' }}>{new Date(selectedCase.createdAt).toLocaleDateString()}</span>
                    </div>
                    <p style={{ margin: 0, fontSize: '0.85rem', color: 'var(--text-primary)', opacity: 0.8 }}>Electronic evidence cluster initialized and assigned to investigator.</p>
                  </div>
                </div>

                {selectedCase.notes && selectedCase.notes.map((note, idx) => (
                  <div key={note.id || idx} className="timeline-node" style={{ position: 'relative' }}>
                    <div style={{ position: 'absolute', left: '-24px', top: '5px', width: '10px', height: '10px', borderRadius: '50%', background: 'var(--text-secondary)', border: '3px solid var(--background-paper)' }} />
                    <div style={{ background: 'var(--background-secondary)', padding: '1rem', borderRadius: '12px', border: '1px solid var(--border-color)' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                        <span style={{ fontWeight: 700, fontSize: '0.8rem', color: 'var(--text-primary)' }}>{note.author_name || "Intel Note"}</span>
                        <span style={{ fontSize: '0.7rem', color: 'var(--text-secondary)' }}>{new Date(note.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                      </div>
                      <p style={{ margin: 0, fontSize: '0.85rem' }}>{note.content}</p>
                    </div>
                  </div>
                ))}

                {selectedCase.status === 'Closed' && (
                  <div className="timeline-node" style={{ position: 'relative' }}>
                    <div style={{ position: 'absolute', left: '-25px', top: '0', width: '12px', height: '12px', borderRadius: '50%', background: 'var(--success)', border: '4px solid var(--background-paper)' }} />
                    <div style={{ background: 'var(--success-faded)', padding: '1rem', borderRadius: '12px', border: '1px solid var(--success)' }}>
                      <span style={{ fontWeight: 700, fontSize: '0.8rem', color: 'var(--success)' }}>Final Disposition: Closed</span>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* NEW: RELATIONSHIP TOPOLOGY (MALTEGO-STYLE) */}
            <div style={{ marginTop: '2.5rem', borderTop: `1px solid var(--divider)`, paddingTop: '1.5rem', marginBottom: '2rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.2rem' }}>
                <label style={{ fontWeight: 700, color: 'var(--primary-color)', fontSize: '0.9rem', letterSpacing: '0.05em' }}>Relationship Topology (Neural Link)</label>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span style={{ fontSize: '0.7rem', fontWeight: 800, color: 'var(--text-secondary)', textTransform: 'uppercase' }}>Entropy: {selectedCase.linked_scans_data?.length > 1 ? '7.4 bits' : '1.2 bits'}</span>
                  <div style={{ width: 8, height: 8, borderRadius: '50%', background: 'var(--primary-color)', animation: 'pulse 2s infinite' }}></div>
                </div>
              </div>

              <div style={{
                background: 'var(--background-secondary)',
                borderRadius: '16px',
                padding: '1.5rem',
                minHeight: '180px',
                border: '1px dashed var(--divider)',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'center'
              }}>
                {selectedCase.linked_scans_data && selectedCase.linked_scans_data.length > 0 ? (
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '15px', justifyContent: 'center', alignItems: 'center' }}>
                    {/* Case Core */}
                    <div style={{
                      width: '64px', height: '64px', borderRadius: '50%',
                      background: `linear-gradient(135deg, ${casePageColors.primary} 0%, ${casePageColors.highlight} 100%)`,
                      color: 'white', display: 'flex', alignItems: 'center', justifyContent: 'center',
                      fontWeight: 800, fontSize: '0.75rem', boxShadow: `0 0 20px ${casePageColors.primary}66`,
                      textAlign: 'center', border: '2px solid rgba(255,255,255,0.2)'
                    }}>INVESTIGATION<br />CORE</div>

                    {/* Linked nodes */}
                    {selectedCase.linked_scans_data.map((scan, sIdx) => (
                      <div key={scan.id || sIdx} style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <div style={{ width: '20px', height: '1px', background: 'var(--divider)' }} />
                        <div style={{
                          padding: '10px 16px', borderRadius: '14px',
                          background: scan.status === 'AI_GENERATED' ? 'var(--error-bg)' : 'var(--info-bg)',
                          border: `1px solid ${scan.status === 'AI_GENERATED' ? 'var(--error)' : 'var(--info)'}`,
                          color: scan.status === 'AI_GENERATED' ? 'var(--error)' : 'var(--info)',
                          fontSize: '0.8rem', fontWeight: 700, boxShadow: 'var(--shadow-sm)'
                        }}>
                          {scan.scan_title || 'Evidence Node'}
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div style={{ textAlign: 'center', color: '#94A3B8' }}>
                    <p style={{ fontSize: '0.85rem', fontStyle: 'italic' }}>No forensic anchors detected for this case.</p>
                  </div>
                )}
              </div>
            </div>

            {/* Add Note Input */}
            <div style={{ display: 'flex', gap: '1rem' }}>
              <textarea
                placeholder="Add a collaborative note..."
                value={noteContent}
                onChange={(e) => setNoteContent(e.target.value)}
                style={{
                  flex: 1, padding: '12px', borderRadius: '10px', border: `1px solid var(--border-color)`,
                  fontSize: '0.9rem', outline: 'none', color: 'var(--text-primary)', resize: 'none', height: '60px', background: 'var(--background-paper)'
                }}
              />
              <button
                onClick={handleAddNote}
                disabled={addingNote}
                style={{
                  background: 'var(--primary-color)', color: 'white', border: 'none', padding: '0 16px',
                  borderRadius: '10px', fontWeight: 700, cursor: 'pointer', transition: 'opacity 0.2s',
                  opacity: addingNote ? 0.7 : 1
                }}
              >
                {addingNote ? '...' : 'Add'}
              </button>
            </div>

            <div style={{ borderTop: `1px solid var(--divider)`, paddingTop: '1.5rem', marginTop: '1.5rem', display: 'flex', justifyContent: 'flex-end' }}>
              <button
                onClick={() => setSelectedCase(null)}
                style={{
                  background: 'var(--primary-color)', color: 'white', border: 'none', padding: '10px 24px',
                  borderRadius: '10px', fontWeight: 700, cursor: 'pointer', fontSize: '0.95rem'
                }}
              >
                Close View
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Create Case Modal */}
      {showCreateModal && (
        <div style={{
          position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
          background: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center',
          zIndex: 1000, backdropFilter: 'blur(4px)'
        }}>
          <div style={{
            background: 'var(--background-paper)', width: '90%', maxWidth: '500px', borderRadius: '24px', padding: '2.5rem',
            boxShadow: 'var(--shadow-lg)',
            border: `1px solid var(--border-color)`,
            color: 'var(--text-primary)'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
              <h2 style={{ fontSize: '1.75rem', fontWeight: 700, color: 'var(--text-primary)', margin: 0 }}>Create New Case</h2>
              <button onClick={() => setShowCreateModal(false)} style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: '#637381' }}>
                <Close />
              </button>
            </div>

            <div style={{ marginBottom: '1.5rem' }}>
              <label style={{ display: 'block', marginBottom: '0.75rem', fontWeight: 600, color: '#637381', fontSize: '0.9rem' }}>Case Title</label>
              <input
                type="text"
                placeholder="Investigation of suspicious content..."
                value={newCase.title}
                onChange={(e) => setNewCase({ ...newCase, title: e.target.value })}
                style={{
                  width: '100%', padding: '12px 16px', borderRadius: '12px', border: `1px solid var(--border-color)`,
                  fontSize: '1rem', outline: 'none', color: 'var(--text-primary)', background: 'var(--background-paper)', boxSizing: 'border-box'
                }}
              />
            </div>

            <div style={{ marginBottom: '1.5rem' }}>
              <label style={{ display: 'block', marginBottom: '0.75rem', fontWeight: 600, color: '#637381', fontSize: '0.9rem' }}>Description</label>
              <textarea
                placeholder="Detailed description of the case..."
                rows={4}
                value={newCase.description}
                onChange={(e) => setNewCase({ ...newCase, description: e.target.value })}
                style={{
                  width: '100%', padding: '12px 16px', borderRadius: '12px', border: `1px solid var(--border-color)`,
                  fontSize: '1rem', outline: 'none', color: 'var(--text-primary)', background: 'var(--background-paper)', resize: 'none', boxSizing: 'border-box'
                }}
              />
            </div>

            <div style={{ marginBottom: '2.5rem', position: 'relative' }}>
              <label style={{ display: 'block', marginBottom: '0.75rem', fontWeight: 600, color: '#637381', fontSize: '0.9rem' }}>Priority</label>
              <select
                value={newCase.priority}
                onChange={(e) => setNewCase({ ...newCase, priority: e.target.value })}
                style={{
                  width: '100%', padding: '12px 16px', borderRadius: '12px', border: `1px solid var(--border-color)`,
                  fontSize: '1rem', outline: 'none', color: 'var(--text-primary)', appearance: 'none', background: 'var(--background-paper)', cursor: 'pointer', boxSizing: 'border-box'
                }}
              >
                <option value="Low">Low</option>
                <option value="Medium">Medium</option>
                <option value="High">High</option>
              </select>
              <ArrowDropDown sx={{ position: 'absolute', right: '16px', bottom: '12px', color: '#637381', pointerEvents: 'none' }} />
            </div>

            <div style={{ display: 'flex', gap: '1rem' }}>
              <button
                onClick={handleCreateCase}
                style={{
                  flex: 1, background: 'var(--primary-color)', color: 'white', border: 'none', padding: '12px',
                  borderRadius: '12px', fontWeight: 700, cursor: 'pointer', fontSize: '1rem'
                }}
              >
                Create Case
              </button>
              <button
                onClick={() => setShowCreateModal(false)}
                style={{
                  flex: 1, background: 'var(--background-secondary)', color: 'var(--text-secondary)', border: '1px solid var(--border-color)', padding: '12px',
                  borderRadius: '12px', fontWeight: 700, cursor: 'pointer', fontSize: '1rem'
                }}
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default CaseManagement;
