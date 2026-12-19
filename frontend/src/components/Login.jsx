import { useState } from 'react'
import { BrainCircuit, LockKeyhole, Mail, LoaderCircle, ShieldCheck } from 'lucide-react'

/** Provides the HRULEX sign-in screen.
 * Authenticates employees and HR administrators through the backend session API.
 */
function Login({ onLogin }) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [isLoading, setIsLoading] = useState(false)

  const handleSubmit = async (event) => {
    event.preventDefault()

    if (isLoading) return

    setError('')
    setIsLoading(true)

    try {
      await onLogin(email.trim(), password)
    } catch (err) {
      setError(err.message || 'Unable to sign in. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-[#080d18] px-4 py-10">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-emerald-400/10 border border-emerald-400/20 mb-5">
            <BrainCircuit className="w-7 h-7 text-emerald-400" />
          </div>

          <h1 className="text-3xl font-semibold tracking-tight text-white">
            HRULEX
          </h1>

          <p className="text-sm text-slate-400 mt-2">
            Agentic HR Policy & Employee Support Assistant
          </p>
        </div>

        <div className="bg-[#111827] border border-white/10 rounded-2xl p-7 shadow-2xl">
          <div className="mb-6">
            <h2 className="text-xl font-semibold text-white">
              Welcome back
            </h2>
            <p className="text-sm text-slate-400 mt-1">
              Sign in to access your HR knowledge assistant.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Email address
              </label>

              <div className="relative">
                <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
                <input
                  type="email"
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  placeholder="you@company.com"
                  required
                  autoComplete="username"
                  className="w-full bg-[#0b1220] border border-white/10 rounded-lg pl-10 pr-4 py-3 text-sm text-white placeholder:text-slate-600 outline-none focus:border-emerald-400/60 transition-colors"
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-300 mb-2">
                Password
              </label>

              <div className="relative">
                <LockKeyhole className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
                <input
                  type="password"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  placeholder="Enter your password"
                  required
                  autoComplete="current-password"
                  className="w-full bg-[#0b1220] border border-white/10 rounded-lg pl-10 pr-4 py-3 text-sm text-white placeholder:text-slate-600 outline-none focus:border-emerald-400/60 transition-colors"
                />
              </div>
            </div>

            {error && (
              <div className="rounded-lg border border-red-400/20 bg-red-400/10 px-4 py-3 text-sm text-red-300">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={isLoading || !email.trim() || !password}
              className="w-full flex items-center justify-center gap-2 rounded-lg bg-emerald-400 hover:bg-emerald-300 disabled:opacity-50 disabled:cursor-not-allowed text-[#08111b] font-semibold text-sm py-3 transition-colors"
            >
              {isLoading ? (
                <>
                  <LoaderCircle className="w-4 h-4 animate-spin" />
                  Signing in...
                </>
              ) : (
                'Sign in'
              )}
            </button>
          </form>

          <div className="flex items-center justify-center gap-2 mt-6 pt-5 border-t border-white/10">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            <p className="text-xs text-slate-500">
              Secure, role-based access
            </p>
          </div>
        </div>

        <p className="text-center text-xs text-slate-600 mt-6">
          Access is provided through your organization's invitation.
        </p>
      </div>
    </div>
  )
}

export default Login