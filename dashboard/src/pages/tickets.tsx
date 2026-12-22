import { useEffect, useState } from "react"
import { StatusBadge } from "@/components/status-badge"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { api } from "@/lib/api"
import { formatDate, type Message, type Ticket } from "@/lib/types"

export function TicketsPage() {
    const [tickets, setTickets] = useState<Ticket[]>([])
    const [selected, setSelected] = useState<Ticket | null>(null)
    const [messages, setMessages] = useState<Message[]>([])

    useEffect(() => {
        api<Ticket[]>("/tickets").then((data) => {
            setTickets(data)
            if (data.length > 0) {
                setSelected(data[0])
                api<Message[]>(`/tickets/${data[0].id}/messages`).then(setMessages)
            }
        })
    }, [])

    async function open(ticket: Ticket) {
        setSelected(ticket)
        setMessages(await api<Message[]>(`/tickets/${ticket.id}/messages`))
    }

    return (
        <div className="grid gap-8 xl:grid-cols-[minmax(0,1.3fr)_minmax(0,1fr)]">
            <div className="min-w-0 self-start overflow-hidden rounded-lg border">
                <Table>
                    <TableHeader>
                        <TableRow>
                            <TableHead className="px-4 py-3">Subject</TableHead>
                            <TableHead className="px-3 py-3">Customer</TableHead>
                            <TableHead className="px-3 py-3">Category</TableHead>
                            <TableHead className="px-4 py-3 text-right">Status</TableHead>
                        </TableRow>
                    </TableHeader>
                    <TableBody>
                        {tickets.map((ticket) => (
                            <TableRow
                                key={ticket.id}
                                onClick={() => open(ticket)}
                                data-state={ticket.id === selected?.id ? "selected" : undefined}
                                className="cursor-pointer"
                            >
                                <TableCell className="min-w-48 max-w-64 px-4 py-3 font-medium whitespace-normal leading-snug">
                                    {ticket.subject}
                                </TableCell>
                                <TableCell className="px-3 py-3 text-muted-foreground whitespace-normal break-words">
                                    {ticket.customer_email}
                                </TableCell>
                                <TableCell className="px-3 py-3 text-muted-foreground whitespace-nowrap">
                                    {ticket.category}
                                </TableCell>
                                <TableCell className="px-4 py-3 text-right whitespace-nowrap">
                                    <StatusBadge status={ticket.status} />
                                </TableCell>
                            </TableRow>
                        ))}
                    </TableBody>
                </Table>
            </div>

            {selected ? (
                <div className="flex min-w-0 flex-col gap-4 rounded-lg border p-5">
                    <div className="flex flex-col gap-2 border-b pb-4">
                        <div className="flex flex-wrap items-start justify-between gap-2">
                            <h2 className="text-base font-medium leading-snug">{selected.subject}</h2>
                            <StatusBadge status={selected.status} />
                        </div>
                        <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-muted-foreground">
                            <span className="break-all">{selected.customer_email}</span>
                            {selected.category && <span>{selected.category}</span>}
                        </div>
                        {selected.proposed_action && (
                            <p className="text-sm text-muted-foreground">
                                Proposed action:{" "}
                                <span className="font-medium text-foreground">
                                    {selected.proposed_action}
                                </span>
                            </p>
                        )}
                    </div>
                    <div className="flex flex-col gap-3">
                        {messages.map((message) => (
                            <div
                                key={message.id}
                                className={
                                    message.direction === "out"
                                        ? "rounded-lg bg-primary p-3.5 text-primary-foreground sm:ml-8"
                                        : "rounded-lg border p-3.5 sm:mr-8"
                                }
                            >
                                <p className="mb-1.5 text-xs opacity-70 break-words">
                                    {message.from_address}, {formatDate(message.created_at)}
                                </p>
                                <p className="text-sm whitespace-pre-wrap break-words leading-relaxed">
                                    {message.body}
                                </p>
                            </div>
                        ))}
                    </div>
                </div>
            ) : (
                <div className="flex min-w-0 items-center justify-center rounded-lg border border-dashed p-8">
                    <p className="text-sm text-muted-foreground">
                        Select a ticket to read the conversation.
                    </p>
                </div>
            )}
        </div>
    )
}