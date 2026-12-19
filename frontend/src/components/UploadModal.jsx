
import { useRef, useState } from 'react'
import {
  FileText,
  FileUp,
  X,
  UploadCloud,
  CheckCircle2,
  AlertCircle,
  LoaderCircle,
  ShieldCheck,
} from 'lucide-react'

/** Handles HR document uploads and access permissions.
 * Supports company-wide and restricted document visibility.
 */
function UploadModal({
  isOpen,
  onClose,
  onUpload,
  isUploading,
  uploadStatus,
}) {
  const [file, setFile] = useState(null)
  const [visibility, setVisibility] = useState('company')
  const [allowedRoles, setAllowedRoles] = useState('employee')
  const [allowedDepartments, setAllowedDepartments] = useState('')
  const fileInputRef = useRef(null)

  if (!isOpen) return null

  const handleSubmit = (event) => {
    event.preventDefault()

    if (!file || isUploading) return

    const roles = allowedRoles
      .split(',')
      .map((role) => role.trim())
      .filter(Boolean)

    const departments = allowedDepartments
      .split(',')
      .map((department) => department.trim())
      .filter(Boolean)

    if (visibility === 'restricted' && !roles.length && !departments.length) {
      return
    }

    onUpload(file, {
      visibility,
      allowedRoles: visibility === 'restricted' ? roles : [],
      allowedDepartments: visibility === 'restricted' ? departments : [],
    })
  }

  const handleClose = () => {
    if (isUploading) return

    setFile(null)
    setVisibility('company')
    setAllowedRoles('employee')
    setAllowedDepartments('')
    onClose()
  }

  const isSuccess = uploadStatus?.toLowerCase().startsWith('indexed')
  const isError = uploadStatus?.toLowerCase().includes('error')

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-md"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) handleClose()
      }}
    >
      <div className="w-full max-w-lg overflow-hidden rounded-3xl border border-emerald-400/15 bg-[#0c1d15] shadow-2xl shadow-black/60">

        {/* Header */}
        <div className="relative border-b border-emerald-400/10 bg-linear-to-br from-emerald-500/15 via-[#10291d] to-amber-500/10 p-6">
          <button
            type="button"
            onClick={handleClose}
            disabled={isUploading}
            className="absolute right-5 top-5 rounded-xl p-2 text-emerald-100/50 transition hover:bg-white/10 hover:text-white disabled:opacity-40"
            aria-label="Close upload dialog"
          >
            <X size={18} />
          </button>

          <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-2xl border border-emerald-300/20 bg-emerald-400/10 shadow-lg shadow-emerald-950/30">
            <UploadCloud size={23} className="text-emerald-300" />
          </div>

          <h2 className="text-xl font-semibold text-emerald-50">
            Ingest HR Document
          </h2>

          <p className="mt-2 max-w-sm text-sm leading-6 text-emerald-100/55">
            Add company knowledge to HRULEX. Documents are processed,
            embedded, and indexed for future retrieval.
          </p>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="space-y-5 p-6">

          {/* File selection */}
          <div>
            <label className="mb-2 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-emerald-100/70">
              <FileText size={14} className="text-amber-300" />
              Knowledge Document
            </label>

            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.txt,.md,.docx"
              className="hidden"
              disabled={isUploading}
              onChange={(event) => {
                setFile(event.target.files?.[0] || null)
              }}
            />

            <button
              type="button"
              disabled={isUploading}
              onClick={() => fileInputRef.current?.click()}
              className="group flex w-full flex-col items-center rounded-2xl border border-dashed border-emerald-300/20 bg-[#081a11] px-5 py-7 text-center transition hover:border-emerald-300/50 hover:bg-emerald-400/4 disabled:opacity-50"
            >
              <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-2xl border border-amber-300/10 bg-amber-300/10 transition group-hover:bg-emerald-400/10">
                <FileUp
                  size={23}
                  className="text-amber-300 transition group-hover:text-emerald-300"
                />
              </div>

              {file ? (
                <>
                  <span className="max-w-full break-all text-sm font-medium text-emerald-200">
                    {file.name}
                  </span>
                  <span className="mt-1 text-xs text-emerald-100/40">
                    {(file.size / 1024 / 1024).toFixed(2)} MB · Click to change
                  </span>
                </>
              ) : (
                <>
                  <span className="text-sm font-medium text-emerald-50/90">
                    Click to browse your files
                  </span>
                  <span className="mt-2 text-xs text-emerald-100/40">
                    PDF, TXT, MD, DOCX
                  </span>
                </>
              )}
            </button>
          </div>

          {/* Document visibility */}
          <div>
            <label className="mb-2 flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-emerald-100/70">
              <ShieldCheck size={14} className="text-amber-300" />
              Document Access
            </label>

            <select
              value={visibility}
              onChange={(event) => setVisibility(event.target.value)}
              disabled={isUploading}
              className="w-full rounded-xl border border-emerald-400/15 bg-[#071810] px-4 py-3 text-sm text-emerald-50 outline-none focus:border-emerald-400/50 disabled:opacity-50"
            >
              <option value="company">Company-wide access</option>
              <option value="restricted">Restricted access</option>
            </select>

            <p className="mt-2 text-[11px] leading-5 text-emerald-100/40">
              Company-wide documents are available to all employees.
              Restricted documents follow the configured access rules.
            </p>
          </div>

          {/* Restricted access settings */}
          {visibility === 'restricted' && (
            <div className="space-y-4 rounded-xl border border-amber-400/15 bg-amber-400/[0.04] p-4">
              <div>
                <label className="mb-2 block text-xs font-semibold text-emerald-100/75">
                  Allowed Roles
                </label>
                <input
                  type="text"
                  value={allowedRoles}
                  onChange={(event) => setAllowedRoles(event.target.value)}
                  placeholder="employee, hr_admin"
                  disabled={isUploading}
                  className="w-full rounded-xl border border-emerald-400/15 bg-[#071810] px-4 py-3 text-sm text-emerald-50 outline-none placeholder:text-emerald-100/25 focus:border-emerald-400/50 disabled:opacity-50"
                />
              </div>

              <div>
                <label className="mb-2 block text-xs font-semibold text-emerald-100/75">
                  Allowed Departments
                </label>
                <input
                  type="text"
                  value={allowedDepartments}
                  onChange={(event) => setAllowedDepartments(event.target.value)}
                  placeholder="Engineering, Finance"
                  disabled={isUploading}
                  className="w-full rounded-xl border border-emerald-400/15 bg-[#071810] px-4 py-3 text-sm text-emerald-50 outline-none placeholder:text-emerald-100/25 focus:border-emerald-400/50 disabled:opacity-50"
                />
              </div>

              <p className="text-[10px] leading-5 text-amber-200/55">
                Separate multiple values with commas. Matching role or
                department permissions determine access.
              </p>
            </div>
          )}

          {/* Upload status */}
          {uploadStatus && (
            <div
              className={`flex items-start gap-3 rounded-xl border p-3 ${
                isSuccess
                  ? 'border-emerald-400/20 bg-emerald-400/6'
                  : isError
                    ? 'border-rose-400/20 bg-rose-400/6'
                    : 'border-amber-300/20 bg-amber-300/5'
              }`}
            >
              {isUploading ? (
                <LoaderCircle
                  size={17}
                  className="mt-0.5 shrink-0 animate-spin text-amber-300"
                />
              ) : isSuccess ? (
                <CheckCircle2
                  size={17}
                  className="mt-0.5 shrink-0 text-emerald-300"
                />
              ) : (
                <AlertCircle
                  size={17}
                  className="mt-0.5 shrink-0 text-rose-300"
                />
              )}

              <p className="text-xs leading-5 text-emerald-50/75">
                {uploadStatus}
              </p>
            </div>
          )}

          {/* Actions */}
          <div className="flex gap-3 pt-1">
            <button
              type="button"
              onClick={handleClose}
              disabled={isUploading}
              className="flex-1 rounded-xl border border-emerald-300/15 px-4 py-3 text-sm font-medium text-emerald-100/70 transition hover:bg-emerald-400/6 hover:text-emerald-50 disabled:opacity-40"
            >
              Cancel
            </button>

            <button
              type="submit"
              disabled={
                !file ||
                isUploading ||
                (visibility === 'restricted' &&
                  !allowedRoles.trim() &&
                  !allowedDepartments.trim())
              }
              className="flex flex-1 items-center justify-center gap-2 rounded-xl bg-linear-to-r from-emerald-500 to-green-600 px-4 py-3 text-sm font-semibold text-white shadow-lg shadow-emerald-950/40 transition hover:from-emerald-400 hover:to-green-500 disabled:cursor-not-allowed disabled:opacity-40"
            >
              {isUploading ? (
                <>
                  <LoaderCircle size={16} className="animate-spin" />
                  Indexing...
                </>
              ) : (
                <>
                  <UploadCloud size={16} />
                  Index Document
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default UploadModal
