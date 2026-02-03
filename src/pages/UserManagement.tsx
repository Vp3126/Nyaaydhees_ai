import { useEffect, useState } from "react";
import { MainLayout } from "@/components/layout/MainLayout";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import {
    Select,
    SelectContent,
    SelectItem,
    SelectTrigger,
    SelectValue,
} from "@/components/ui/select";
import {
    Table,
    TableBody,
    TableCell,
    TableHead,
    TableHeader,
    TableRow,
} from "@/components/ui/table";
import {
    DropdownMenu,
    DropdownMenuContent,
    DropdownMenuItem,
    DropdownMenuLabel,
    DropdownMenuSeparator,
    DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import {
    Users,
    Search,
    MoreVertical,
    Eye,
    Edit,
    Power,
    PowerOff,
    Trash2,
    UserCog,
    Shield,
    Scale,
    Briefcase,
} from "lucide-react";
import { toast } from "sonner";

interface User {
    _id: string;
    name: string;
    email: string;
    mobile: string;
    role: string;
    status: string;
    is_active: boolean;
    court_name?: string;
    court_level?: string;
    designation?: string;
    department?: string;
    created_at: string;
    last_login?: string;
    login_count?: number;
}

interface UserStats {
    total_users: number;
    total_admins: number;
    total_judges: number;
    total_clerks: number;
    total_super_owners: number;
    active_users: number;
    inactive_users: number;
    pending_approvals: number;
    approved_users: number;
    rejected_users: number;
}

const UserManagement = () => {
    const [users, setUsers] = useState<User[]>([]);
    const [stats, setStats] = useState<UserStats | null>(null);
    const [loading, setLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState("");
    const [roleFilter, setRoleFilter] = useState("all");
    const [statusFilter, setStatusFilter] = useState("all");
    const [activeFilter, setActiveFilter] = useState("all");

    useEffect(() => {
        fetchStats();
        fetchUsers();
    }, []);

    useEffect(() => {
        fetchUsers();
    }, [roleFilter, statusFilter, activeFilter, searchTerm]);

    const fetchStats = async () => {
        try {
            const token = localStorage.getItem("token");
            const response = await fetch("/api/admin/users/stats", {
                headers: {
                    Authorization: `Bearer ${token}`,
                },
            });

            if (!response.ok) throw new Error("Failed to fetch stats");

            const data = await response.json();
            setStats(data);
        } catch (error: any) {
            toast.error("Failed to load statistics", {
                description: error.message,
            });
        }
    };

    const fetchUsers = async () => {
        try {
            const token = localStorage.getItem("token");
            const params = new URLSearchParams();

            if (roleFilter !== "all") params.append("role", roleFilter);
            if (statusFilter !== "all") params.append("status", statusFilter);
            if (activeFilter !== "all") params.append("is_active", activeFilter);
            if (searchTerm) params.append("search", searchTerm);

            const response = await fetch(`/api/admin/users?${params.toString()}`, {
                headers: {
                    Authorization: `Bearer ${token}`,
                },
            });

            if (!response.ok) throw new Error("Failed to fetch users");

            const data = await response.json();
            setUsers(data);
        } catch (error: any) {
            toast.error("Failed to load users", {
                description: error.message,
            });
        } finally {
            setLoading(false);
        }
    };

    const handleDeactivate = async (userId: string, userName: string) => {
        if (!confirm(`Are you sure you want to deactivate ${userName}?`)) return;

        try {
            const token = localStorage.getItem("token");
            const response = await fetch(`/api/admin/users/${userId}/deactivate`, {
                method: "PUT",
                headers: {
                    Authorization: `Bearer ${token}`,
                },
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || "Failed to deactivate user");
            }

            toast.success("User Deactivated", {
                description: `${userName} has been deactivated successfully.`,
            });

            fetchUsers();
            fetchStats();
        } catch (error: any) {
            toast.error("Deactivation Failed", {
                description: error.message,
            });
        }
    };

    const handleActivate = async (userId: string, userName: string) => {
        try {
            const token = localStorage.getItem("token");
            const response = await fetch(`/api/admin/users/${userId}/activate`, {
                method: "PUT",
                headers: {
                    Authorization: `Bearer ${token}`,
                },
            });

            if (!response.ok) throw new Error("Failed to activate user");

            toast.success("User Activated", {
                description: `${userName} has been activated successfully.`,
            });

            fetchUsers();
            fetchStats();
        } catch (error: any) {
            toast.error("Activation Failed", {
                description: error.message,
            });
        }
    };

    const handleDelete = async (userId: string, userName: string) => {
        if (!confirm(`Are you sure you want to delete ${userName}? This action cannot be undone.`)) return;

        try {
            const token = localStorage.getItem("token");
            const response = await fetch(`/api/admin/users/${userId}`, {
                method: "DELETE",
                headers: {
                    Authorization: `Bearer ${token}`,
                },
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || "Failed to delete user");
            }

            toast.success("User Deleted", {
                description: `${userName} has been deleted successfully.`,
            });

            fetchUsers();
            fetchStats();
        } catch (error: any) {
            toast.error("Deletion Failed", {
                description: error.message,
            });
        }
    };

    const getRoleBadge = (role: string) => {
        const roleConfig: Record<string, { label: string; variant: "default" | "secondary" | "destructive" | "outline" }> = {
            super_owner: { label: "Super Owner", variant: "destructive" },
            admin: { label: "Admin", variant: "default" },
            judge: { label: "Judge", variant: "secondary" },
            clerk: { label: "Clerk", variant: "outline" },
        };

        const config = roleConfig[role] || { label: role, variant: "outline" };
        return <Badge variant={config.variant}>{config.label}</Badge>;
    };

    const getStatusBadge = (status: string) => {
        const statusConfig: Record<string, { variant: "default" | "secondary" | "destructive" | "outline" }> = {
            approved: { variant: "default" },
            pending: { variant: "secondary" },
            rejected: { variant: "destructive" },
        };

        const config = statusConfig[status] || { variant: "outline" };
        return <Badge variant={config.variant}>{status}</Badge>;
    };

    return (
        <MainLayout>
            <div className="space-y-6">
                {/* Header */}
                <div className="space-y-2">
                    <span className="text-primary font-medium tracking-widest uppercase text-sm">
                        Administration
                    </span>
                    <h1 className="font-serif text-4xl font-bold text-foreground">
                        User Management
                    </h1>
                    <p className="text-muted-foreground text-lg">
                        Manage all users, roles, and permissions
                    </p>
                </div>

                {/* Statistics Cards */}
                {stats && (
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                        <Card>
                            <CardHeader className="pb-2">
                                <CardDescription>Total Users</CardDescription>
                                <CardTitle className="text-3xl">{stats.total_users}</CardTitle>
                            </CardHeader>
                        </Card>
                        <Card>
                            <CardHeader className="pb-2">
                                <CardDescription>Active Users</CardDescription>
                                <CardTitle className="text-3xl text-green-600">
                                    {stats.active_users}
                                </CardTitle>
                            </CardHeader>
                        </Card>
                        <Card>
                            <CardHeader className="pb-2">
                                <CardDescription>Inactive Users</CardDescription>
                                <CardTitle className="text-3xl text-red-600">
                                    {stats.inactive_users}
                                </CardTitle>
                            </CardHeader>
                        </Card>
                        <Card>
                            <CardHeader className="pb-2">
                                <CardDescription>Pending Approvals</CardDescription>
                                <CardTitle className="text-3xl text-yellow-600">
                                    {stats.pending_approvals}
                                </CardTitle>
                            </CardHeader>
                        </Card>
                    </div>
                )}

                {/* Filters */}
                <Card>
                    <CardHeader>
                        <CardTitle>Filters</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                            <div className="relative">
                                <Search className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
                                <Input
                                    placeholder="Search by name or email..."
                                    value={searchTerm}
                                    onChange={(e) => setSearchTerm(e.target.value)}
                                    className="pl-9"
                                />
                            </div>

                            <Select value={roleFilter} onValueChange={setRoleFilter}>
                                <SelectTrigger>
                                    <SelectValue placeholder="Filter by role" />
                                </SelectTrigger>
                                <SelectContent>
                                    <SelectItem value="all">All Roles</SelectItem>
                                    <SelectItem value="super_owner">Super Owner</SelectItem>
                                    <SelectItem value="admin">Admin</SelectItem>
                                    <SelectItem value="judge">Judge</SelectItem>
                                    <SelectItem value="clerk">Clerk</SelectItem>
                                </SelectContent>
                            </Select>

                            <Select value={statusFilter} onValueChange={setStatusFilter}>
                                <SelectTrigger>
                                    <SelectValue placeholder="Filter by status" />
                                </SelectTrigger>
                                <SelectContent>
                                    <SelectItem value="all">All Status</SelectItem>
                                    <SelectItem value="approved">Approved</SelectItem>
                                    <SelectItem value="pending">Pending</SelectItem>
                                    <SelectItem value="rejected">Rejected</SelectItem>
                                </SelectContent>
                            </Select>

                            <Select value={activeFilter} onValueChange={setActiveFilter}>
                                <SelectTrigger>
                                    <SelectValue placeholder="Filter by active status" />
                                </SelectTrigger>
                                <SelectContent>
                                    <SelectItem value="all">All</SelectItem>
                                    <SelectItem value="true">Active</SelectItem>
                                    <SelectItem value="false">Inactive</SelectItem>
                                </SelectContent>
                            </Select>
                        </div>
                    </CardContent>
                </Card>

                {/* Users Table */}
                <Card>
                    <CardHeader>
                        <CardTitle>All Users ({users.length})</CardTitle>
                    </CardHeader>
                    <CardContent>
                        {loading ? (
                            <div className="text-center py-12">
                                <p className="text-muted-foreground">Loading users...</p>
                            </div>
                        ) : users.length === 0 ? (
                            <div className="text-center py-12">
                                <Users className="h-12 w-12 mx-auto text-muted-foreground mb-4" />
                                <p className="text-muted-foreground">No users found</p>
                            </div>
                        ) : (
                            <div className="rounded-md border">
                                <Table>
                                    <TableHeader>
                                        <TableRow>
                                            <TableHead>Name</TableHead>
                                            <TableHead>Email</TableHead>
                                            <TableHead>Role</TableHead>
                                            <TableHead>Status</TableHead>
                                            <TableHead>Active</TableHead>
                                            <TableHead>Court/Dept</TableHead>
                                            <TableHead className="text-right">Actions</TableHead>
                                        </TableRow>
                                    </TableHeader>
                                    <TableBody>
                                        {users.map((user) => (
                                            <TableRow key={user._id}>
                                                <TableCell className="font-medium">{user.name}</TableCell>
                                                <TableCell>{user.email}</TableCell>
                                                <TableCell>{getRoleBadge(user.role)}</TableCell>
                                                <TableCell>{getStatusBadge(user.status)}</TableCell>
                                                <TableCell>
                                                    {user.is_active ? (
                                                        <Badge variant="outline" className="bg-green-50 text-green-700 border-green-200">
                                                            Active
                                                        </Badge>
                                                    ) : (
                                                        <Badge variant="outline" className="bg-red-50 text-red-700 border-red-200">
                                                            Inactive
                                                        </Badge>
                                                    )}
                                                </TableCell>
                                                <TableCell className="text-sm text-muted-foreground">
                                                    {user.court_name || user.department || "-"}
                                                </TableCell>
                                                <TableCell className="text-right">
                                                    <DropdownMenu>
                                                        <DropdownMenuTrigger asChild>
                                                            <Button variant="ghost" size="sm">
                                                                <MoreVertical className="h-4 w-4" />
                                                            </Button>
                                                        </DropdownMenuTrigger>
                                                        <DropdownMenuContent align="end">
                                                            <DropdownMenuLabel>Actions</DropdownMenuLabel>
                                                            <DropdownMenuSeparator />
                                                            {user.is_active ? (
                                                                <DropdownMenuItem
                                                                    onClick={() => handleDeactivate(user._id, user.name)}
                                                                    className="text-orange-600"
                                                                >
                                                                    <PowerOff className="h-4 w-4 mr-2" />
                                                                    Deactivate
                                                                </DropdownMenuItem>
                                                            ) : (
                                                                <DropdownMenuItem
                                                                    onClick={() => handleActivate(user._id, user.name)}
                                                                    className="text-green-600"
                                                                >
                                                                    <Power className="h-4 w-4 mr-2" />
                                                                    Activate
                                                                </DropdownMenuItem>
                                                            )}
                                                            {user.role !== "super_owner" && (
                                                                <DropdownMenuItem
                                                                    onClick={() => handleDelete(user._id, user.name)}
                                                                    className="text-red-600"
                                                                >
                                                                    <Trash2 className="h-4 w-4 mr-2" />
                                                                    Delete
                                                                </DropdownMenuItem>
                                                            )}
                                                        </DropdownMenuContent>
                                                    </DropdownMenu>
                                                </TableCell>
                                            </TableRow>
                                        ))}
                                    </TableBody>
                                </Table>
                            </div>
                        )}
                    </CardContent>
                </Card>
            </div>
        </MainLayout>
    );
};

export default UserManagement;
