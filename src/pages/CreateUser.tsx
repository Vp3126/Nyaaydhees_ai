import { useState } from "react";
import { MainLayout } from "@/components/layout/MainLayout";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { UserPlus, AlertCircle, CheckCircle2 } from "lucide-react";
import { Alert, AlertDescription } from "@/components/ui/alert";

const CreateUser = () => {
    // Get logged-in user's role
    const loggedInUser = JSON.parse(localStorage.getItem('user') || '{}');
    const isSuperOwner = loggedInUser.role === 'super_owner';

    const [role, setRole] = useState<"admin" | "judge" | "clerk">(isSuperOwner ? "admin" : "judge");
    const [formData, setFormData] = useState({
        name: "",
        email: "",
        mobile: "",
        password: "",
        confirmPassword: "",
        court_level: "",
        court_name: "",
        designation: "",
        judge_code: "",
        department: "",
        employee_id: ""
    });
    const [error, setError] = useState("");
    const [success, setSuccess] = useState(false);
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError("");
        setSuccess(false);

        if (formData.password !== formData.confirmPassword) {
            setError("Passwords do not match");
            return;
        }

        if (formData.password.length < 8) {
            setError("Password must be at least 8 characters");
            return;
        }

        setLoading(true);

        try {
            const token = localStorage.getItem('token');
            const payload = {
                name: formData.name,
                email: formData.email,
                mobile: formData.mobile,
                password: formData.password,
                role: role,
                court_level: formData.court_level,
                court_name: formData.court_name,
                ...(role === "judge" || role === "admin" ? {
                    designation: formData.designation,
                    judge_code: formData.judge_code
                } : {
                    department: formData.department,
                    employee_id: formData.employee_id
                })
            };

            const response = await fetch('/api/auth/signup', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify(payload)
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'User creation failed');
            }

            setSuccess(true);
            // Reset form
            setFormData({
                name: "",
                email: "",
                mobile: "",
                password: "",
                confirmPassword: "",
                court_level: "",
                court_name: "",
                designation: "",
                judge_code: "",
                department: "",
                employee_id: ""
            });

        } catch (err: any) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <MainLayout>
            <div className="space-y-6">
                <div className="space-y-2 text-center">
                    <span className="text-primary font-medium tracking-widest uppercase text-sm">Administration</span>
                    <h1 className="font-serif text-4xl font-bold text-foreground">Create New User</h1>
                    <p className="text-muted-foreground text-lg">
                        Add new Admin, Judge, or Clerk accounts to the system
                    </p>
                </div>

                <Card className="max-w-4xl mx-auto border-border/50 shadow-lg">
                    <CardHeader>
                        <CardTitle className="flex items-center gap-2">
                            <UserPlus className="h-5 w-5 text-primary" />
                            User Registration Form
                        </CardTitle>
                        <CardDescription>Fill in the details to create a new user account</CardDescription>
                    </CardHeader>
                    <CardContent className="p-6">
                        <form onSubmit={handleSubmit} className="space-y-6">
                            {error && (
                                <Alert variant="destructive">
                                    <AlertCircle className="h-4 w-4" />
                                    <AlertDescription>{error}</AlertDescription>
                                </Alert>
                            )}

                            {success && (
                                <Alert className="border-success bg-success/10">
                                    <CheckCircle2 className="h-4 w-4 text-success" />
                                    <AlertDescription className="text-success">
                                        User created successfully! They can now login with their credentials.
                                    </AlertDescription>
                                </Alert>
                            )}

                            {/* Role Selection */}
                            <div className="space-y-2">
                                <Label className="text-base font-semibold">Select Role *</Label>
                                <Select value={role} onValueChange={(value: "admin" | "judge" | "clerk") => setRole(value)}>
                                    <SelectTrigger className="h-12 text-base border-border/50 focus:ring-primary">
                                        <SelectValue />
                                    </SelectTrigger>
                                    <SelectContent>
                                        {isSuperOwner && <SelectItem value="admin" className="text-base">🔐 Admin</SelectItem>}
                                        <SelectItem value="judge" className="text-base">👨‍⚖️ Judge</SelectItem>
                                        <SelectItem value="clerk" className="text-base">👩‍💼 Clerk</SelectItem>
                                    </SelectContent>
                                </Select>
                            </div>

                            <div className="h-px bg-border/30" />

                            {/* Personal Information */}
                            <div className="space-y-4">
                                <h3 className="font-semibold text-base">Personal Information</h3>
                                {/* Common Fields */}
                                <div className="grid grid-cols-2 gap-4">
                                    <div className="space-y-2">
                                        <Label htmlFor="name">Full Name *</Label>
                                        <Input
                                            id="name"
                                            placeholder="Full Name"
                                            value={formData.name}
                                            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                                            required
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <Label htmlFor="email">Official Email *</Label>
                                        <Input
                                            id="email"
                                            type="email"
                                            placeholder="email@court.gov.in"
                                            value={formData.email}
                                            onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                                            required
                                        />
                                    </div>
                                </div>

                                <div className="space-y-2">
                                    <Label htmlFor="mobile">Mobile Number *</Label>
                                    <Input
                                        id="mobile"
                                        type="tel"
                                        placeholder="+91 98765 43210"
                                        value={formData.mobile}
                                        onChange={(e) => setFormData({ ...formData, mobile: e.target.value })}
                                        required
                                    />
                                </div>
                            </div>

                            <div className="h-px bg-border/30" />

                            {/* Court Information */}
                            <div className="space-y-4">
                                <h3 className="font-semibold text-base">Court Information</h3>

                                <div className="grid grid-cols-2 gap-4">
                                    <div className="space-y-2">
                                        <Label htmlFor="court_level">Court Level *</Label>
                                        <Select value={formData.court_level} onValueChange={(value) => setFormData({ ...formData, court_level: value })}>
                                            <SelectTrigger>
                                                <SelectValue placeholder="Select level" />
                                            </SelectTrigger>
                                            <SelectContent>
                                                <SelectItem value="Supreme Court">Supreme Court</SelectItem>
                                                <SelectItem value="High Court">High Court</SelectItem>
                                                <SelectItem value="District Court">District Court</SelectItem>
                                            </SelectContent>
                                        </Select>
                                    </div>
                                    <div className="space-y-2">
                                        <Label htmlFor="court_name">Court Name *</Label>
                                        <Input
                                            id="court_name"
                                            placeholder="Delhi High Court"
                                            value={formData.court_name}
                                            onChange={(e) => setFormData({ ...formData, court_name: e.target.value })}
                                            required
                                        />
                                    </div>
                                </div>
                            </div>

                            <div className="h-px bg-border/30" />

                            {/* Role-Specific Details */}
                            <div className="space-y-4">
                                <h3 className="font-semibold text-base">Role-Specific Details</h3>
                                {/* Role-Specific Fields */}
                                {role === "judge" || role === "admin" ? (
                                    <div className="grid grid-cols-2 gap-4">
                                        <div className="space-y-2">
                                            <Label htmlFor="designation">Designation *</Label>
                                            <Input
                                                id="designation"
                                                placeholder={role === "admin" ? "Chief Administrator" : "Additional Judge"}
                                                value={formData.designation}
                                                onChange={(e) => setFormData({ ...formData, designation: e.target.value })}
                                                required
                                            />
                                        </div>
                                        <div className="space-y-2">
                                            <Label htmlFor="judge_code">{role === "admin" ? "Admin Code" : "Judge Code"} (Optional)</Label>
                                            <Input
                                                id="judge_code"
                                                placeholder={role === "admin" ? "ADM-2024-001" : "JDG-2024-001"}
                                                value={formData.judge_code}
                                                onChange={(e) => setFormData({ ...formData, judge_code: e.target.value })}
                                            />
                                        </div>
                                    </div>
                                ) : (
                                    <div className="grid grid-cols-2 gap-4">
                                        <div className="space-y-2">
                                            <Label htmlFor="department">Department *</Label>
                                            <Select value={formData.department} onValueChange={(value) => setFormData({ ...formData, department: value })}>
                                                <SelectTrigger>
                                                    <SelectValue placeholder="Select department" />
                                                </SelectTrigger>
                                                <SelectContent>
                                                    <SelectItem value="Filing">Filing</SelectItem>
                                                    <SelectItem value="Registry">Registry</SelectItem>
                                                    <SelectItem value="Records">Records</SelectItem>
                                                </SelectContent>
                                            </Select>
                                        </div>
                                        <div className="space-y-2">
                                            <Label htmlFor="employee_id">Employee ID (Optional)</Label>
                                            <Input
                                                id="employee_id"
                                                placeholder="EMP-2024-001"
                                                value={formData.employee_id}
                                                onChange={(e) => setFormData({ ...formData, employee_id: e.target.value })}
                                            />
                                        </div>
                                    </div>
                                )}
                            </div>

                            <div className="h-px bg-border/30" />

                            {/* Security Credentials */}
                            <div className="space-y-4">
                                <h3 className="font-semibold text-base">Security Credentials</h3>
                                {/* Password Fields */}
                                <div className="grid grid-cols-2 gap-4">
                                    <div className="space-y-2">
                                        <Label htmlFor="password">Password *</Label>
                                        <Input
                                            id="password"
                                            type="password"
                                            placeholder="Min 8 characters"
                                            value={formData.password}
                                            onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                                            required
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <Label htmlFor="confirmPassword">Confirm Password *</Label>
                                        <Input
                                            id="confirmPassword"
                                            type="password"
                                            placeholder="Re-enter password"
                                            value={formData.confirmPassword}
                                            onChange={(e) => setFormData({ ...formData, confirmPassword: e.target.value })}
                                            required
                                        />
                                    </div>
                                </div>
                            </div>

                            <div className="pt-2">
                                <Button
                                    type="submit"
                                    className="w-full h-12 text-base bg-primary text-primary-foreground hover:bg-primary/90 font-semibold"
                                    disabled={loading}
                                >
                                    {loading ? (
                                        <>
                                            <div className="mr-2 h-4 w-4 animate-spin rounded-full border-2 border-background border-t-transparent" />
                                            Creating User Account...
                                        </>
                                    ) : (
                                        <>
                                            <UserPlus className="mr-2 h-5 w-5" />
                                            Create User Account
                                        </>
                                    )}
                                </Button>
                            </div>
                        </form>
                    </CardContent>
                </Card>
            </div>
        </MainLayout>
    );
};

export default CreateUser;
