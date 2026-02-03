import { useEffect, useState } from "react";
import { MainLayout } from "@/components/layout/MainLayout";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { CheckCircle, XCircle, User, Mail, Phone, Building, Briefcase } from "lucide-react";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { RejectReasonModal } from "@/components/admin/RejectReasonModal";
import { toast } from "sonner";

interface PendingUser {
    _id: string;
    name: string;
    email: string;
    mobile: string;
    role: string;
    court_level?: string;
    court_name?: string;
    designation?: string;
    department?: string;
    created_at: string;
}

const AdminApprovals = () => {
    const [pendingUsers, setPendingUsers] = useState<PendingUser[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [rejectModalOpen, setRejectModalOpen] = useState(false);
    const [selectedUser, setSelectedUser] = useState<PendingUser | null>(null);
    const [isRejecting, setIsRejecting] = useState(false);

    useEffect(() => {
        fetchPendingUsers();
    }, []);

    const fetchPendingUsers = async () => {
        try {
            const token = localStorage.getItem('token');
            const response = await fetch('/api/admin/pending-users', {
                headers: {
                    'Authorization': `Bearer ${token}`
                }
            });

            if (!response.ok) {
                throw new Error('Failed to fetch pending users');
            }

            const data = await response.json();
            setPendingUsers(data);
        } catch (err: any) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    const handleApprove = async (userId: string) => {
        try {
            const token = localStorage.getItem('token');
            const response = await fetch(`/api/admin/approve-user/${userId}`, {
                method: 'PUT',
                headers: {
                    'Authorization': `Bearer ${token}`
                }
            });

            if (!response.ok) {
                throw new Error('Failed to approve user');
            }

            const result = await response.json();

            // Remove from pending list
            setPendingUsers(pendingUsers.filter(u => u._id !== userId));

            toast.success("User Approved", {
                description: "Approval email has been sent to the user."
            });
        } catch (err: any) {
            setError(err.message);
            toast.error("Approval Failed", {
                description: err.message
            });
        }
    };

    const openRejectModal = (user: PendingUser) => {
        setSelectedUser(user);
        setRejectModalOpen(true);
    };

    const handleRejectSubmit = async (reason: string) => {
        if (!selectedUser) return;

        setIsRejecting(true);
        try {
            const token = localStorage.getItem('token');
            const response = await fetch(`/api/admin/reject-user/${selectedUser._id}`, {
                method: 'PUT',
                headers: {
                    'Authorization': `Bearer ${token}`,
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ reason })
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || 'Failed to reject user');
            }

            // Remove from pending list
            setPendingUsers(pendingUsers.filter(u => u._id !== selectedUser._id));

            toast.success("User Rejected", {
                description: "Rejection email with reason has been sent to the user."
            });

            setRejectModalOpen(false);
            setSelectedUser(null);
        } catch (err: any) {
            setError(err.message);
            toast.error("Rejection Failed", {
                description: err.message
            });
        } finally {
            setIsRejecting(false);
        }
    };

    return (
        <MainLayout>
            <div className="space-y-6">
                <div className="space-y-2">
                    <span className="text-primary font-medium tracking-widest uppercase text-sm">Administration</span>
                    <h1 className="font-serif text-4xl font-bold text-foreground">User Approvals</h1>
                    <p className="text-muted-foreground text-lg">
                        Review and approve pending user registrations
                    </p>
                </div>

                {error && (
                    <Alert variant="destructive">
                        <AlertDescription>{error}</AlertDescription>
                    </Alert>
                )}

                {loading ? (
                    <Card>
                        <CardContent className="p-12 text-center">
                            <p className="text-muted-foreground">Loading pending users...</p>
                        </CardContent>
                    </Card>
                ) : pendingUsers.length === 0 ? (
                    <Card>
                        <CardContent className="p-12 text-center space-y-4">
                            <div className="flex justify-center">
                                <div className="rounded-full bg-muted p-4">
                                    <CheckCircle className="h-8 w-8 text-muted-foreground" />
                                </div>
                            </div>
                            <div className="space-y-2">
                                <h3 className="font-semibold text-lg">No Pending Approvals</h3>
                                <p className="text-muted-foreground">All user registrations have been processed</p>
                            </div>
                        </CardContent>
                    </Card>
                ) : (
                    <div className="grid gap-4">
                        {pendingUsers.map((user) => (
                            <Card key={user._id}>
                                <CardHeader>
                                    <div className="flex items-start justify-between">
                                        <div className="flex items-center gap-4">
                                            <Avatar className="h-12 w-12">
                                                <AvatarFallback className="bg-primary/10 text-primary">
                                                    {user.name.split(' ').map(n => n[0]).join('').toUpperCase()}
                                                </AvatarFallback>
                                            </Avatar>
                                            <div>
                                                <CardTitle className="text-xl">{user.name}</CardTitle>
                                                <CardDescription>
                                                    {user.role === 'judge' ? '👨‍⚖️ Judge' : '👩‍💼 Clerk'}
                                                </CardDescription>
                                            </div>
                                        </div>
                                        <Badge variant="secondary">Pending</Badge>
                                    </div>
                                </CardHeader>
                                <CardContent className="space-y-4">
                                    <div className="grid grid-cols-2 gap-4">
                                        <div className="flex items-center gap-2 text-sm">
                                            <Mail className="h-4 w-4 text-muted-foreground" />
                                            <span>{user.email}</span>
                                        </div>
                                        <div className="flex items-center gap-2 text-sm">
                                            <Phone className="h-4 w-4 text-muted-foreground" />
                                            <span>{user.mobile}</span>
                                        </div>
                                        <div className="flex items-center gap-2 text-sm">
                                            <Building className="h-4 w-4 text-muted-foreground" />
                                            <span>{user.court_level} - {user.court_name}</span>
                                        </div>
                                        {user.role === 'judge' && user.designation && (
                                            <div className="flex items-center gap-2 text-sm">
                                                <Briefcase className="h-4 w-4 text-muted-foreground" />
                                                <span>{user.designation}</span>
                                            </div>
                                        )}
                                        {user.role === 'clerk' && user.department && (
                                            <div className="flex items-center gap-2 text-sm">
                                                <Briefcase className="h-4 w-4 text-muted-foreground" />
                                                <span>{user.department} Department</span>
                                            </div>
                                        )}
                                    </div>

                                    <div className="flex gap-2 pt-2">
                                        <Button
                                            onClick={() => handleApprove(user._id)}
                                            className="flex-1 bg-success text-success-foreground hover:bg-success/90"
                                        >
                                            <CheckCircle className="h-4 w-4 mr-2" />
                                            Approve
                                        </Button>
                                        <Button
                                            onClick={() => openRejectModal(user)}
                                            variant="destructive"
                                            className="flex-1"
                                        >
                                            <XCircle className="h-4 w-4 mr-2" />
                                            Reject
                                        </Button>
                                    </div>
                                </CardContent>
                            </Card>
                        ))}
                    </div>
                )}

                {/* Reject Reason Modal */}
                <RejectReasonModal
                    isOpen={rejectModalOpen}
                    onClose={() => {
                        setRejectModalOpen(false);
                        setSelectedUser(null);
                    }}
                    onSubmit={handleRejectSubmit}
                    userName={selectedUser?.name || ""}
                    isLoading={isRejecting}
                />
            </div>
        </MainLayout>
    );
};

export default AdminApprovals;
