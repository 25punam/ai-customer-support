import { useEffect, useState } from "react"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { type AuthMode, fetchSession, isLoggedIn, logout } from "@/lib/api"
import { EventsPage } from "@/pages/events"
import { KnowledgeBasePage } from "@/pages/knowledge-base"
import { LoginPage } from "@/pages/login"
import { TicketsPage } from "@/pages/tickets"

export default function App() {
  const [mode, setMode] = useState<AuthMode>(isLoggedIn() ? "admin" : "demo")
  const [showLogin, setShowLogin] = useState(false)

  useEffect(() => {
    fetchSession().then((serverMode) => setMode(serverMode))
  }, [])

  if (showLogin) {
    return (
      <LoginPage
        onLogin={() => {
          setMode("admin")
          setShowLogin(false)
        }}
        onCancel={() => setShowLogin(false)}
      />
    )
  }

  function logOut() {
    logout()
    setMode("demo")
  }

  const readOnly = mode === "demo"

  return (
    <div className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8">
      <header className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <h1 className="text-lg font-semibold">Harbor &amp; Pine support</h1>
          <Badge variant={readOnly ? "secondary" : "default"}>
            {readOnly ? "Read-only demo" : "Live admin"}
          </Badge>
        </div>
        {readOnly ? (
          <Button variant="outline" onClick={() => setShowLogin(true)}>
            Admin sign in
          </Button>
        ) : (
          <Button variant="outline" onClick={logOut}>
            Log out
          </Button>
        )}
      </header>
      {readOnly && (
        <p className="mb-6 rounded-lg border bg-muted/40 px-4 py-2.5 text-sm text-muted-foreground">
          Public read-only demo displaying sample Harbor &amp; Pine data. Gmail polling, editing,
          and live customer records remain protected behind admin sign-in.
        </p>
      )}
      <Tabs key={mode} defaultValue="events">
        <TabsList>
          <TabsTrigger value="events">Events</TabsTrigger>
          <TabsTrigger value="tickets">Tickets</TabsTrigger>
          <TabsTrigger value="knowledge-base">Knowledge base</TabsTrigger>
        </TabsList>
        <TabsContent value="events" className="mt-4">
          <EventsPage readOnly={readOnly} />
        </TabsContent>
        <TabsContent value="tickets" className="mt-4">
          <TicketsPage />
        </TabsContent>
        <TabsContent value="knowledge-base" className="mt-4">
          <KnowledgeBasePage readOnly={readOnly} />
        </TabsContent>
      </Tabs>
    </div>
  )
}