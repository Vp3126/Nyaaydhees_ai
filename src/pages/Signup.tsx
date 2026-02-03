import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Checkbox } from "@/components/ui/checkbox";
import { Scale, User, Mail, Phone, Building, AlertCircle, CheckCircle2 } from "lucide-react";
import { Alert, AlertDescription } from "@/components/ui/alert";

const Signup = () => {
    const navigate = useNavigate();
    const [role, setRole] = useState<"judge" | "clerk">("judge");
    const [formData, setFormData] = useState({
        name: "",
        email: "",
        mobile: "",
        password: "",
        confirmPassword: "",
        court_level: "",
        court_name: "",
        // Judge/Admin specific
        designation: "",
        judge_code: "",
        // Clerk specific
        department: "",
        employee_id: ""
    });
    const [termsAccepted, setTermsAccepted] = useState(false);
    const [error, setError] = useState("");
    const [success, setSuccess] = useState(false);
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError("");

        // Validation
        if (formData.password !== formData.confirmPassword) {
            setError("Passwords do not match");
            return;
        }

        if (formData.password.length < 8) {
            setError("Password must be at least 8 characters");
            return;
        }

        if (!termsAccepted) {
            setError("Please accept the terms and conditions");
            return;
        }

        setLoading(true);

        try {
            const payload = {
                name: formData.name,
                email: formData.email,
                mobile: formData.mobile,
                password: formData.password,
                role: role,
                court_level: formData.court_level,
                court_name: formData.court_name,
                ...(role === "judge" ? {
                    designation: formData.designation,
                    judge_code: formData.judge_code
                } : {
                    department: formData.department,
                    employee_id: formData.employee_id
                })
            };

            const response = await fetch('/api/auth/signup', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Registration failed');
            }

            setSuccess(true);
            setTimeout(() => navigate('/login'), 3000);

        } catch (err: any) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    if (success) {
        return (
            <div className="min-h-screen flex items-center justify-center bg-background p-4">
                <Card className="w-full max-w-md">
                    <CardContent className="pt-6">
                        <div className="text-center space-y-4">
                            <div className="flex justify-center">
                                <div className="rounded-full bg-success/20 p-4">
                                    <CheckCircle2 className="h-12 w-12 text-success" />
                                </div>
                            </div>
                            <h2 className="font-serif text-2xl font-bold">Registration Successful!</h2>
                            <p className="text-muted-foreground">
                                Your account has been created and is pending approval from the administrator.
                                You will be notified via email once approved.
                            </p>
                            <Button onClick={() => navigate('/login')} className="w-full">
                                Go to Login
                            </Button>
                        </div>
                    </CardContent>
                </Card>
            </div>
        );
    }

    return (
        <div className="min-h-screen flex items-center justify-center bg-background p-4 py-12">
            <div className="w-full max-w-2xl space-y-6">
                {/* Header */}
                <div className="text-center space-y-2">
                    <div className="flex justify-center mb-4">
                        <div className="rounded-full bg-primary p-4">
                            <Scale className="h-12 w-12 text-primary-foreground" />
                        </div>
                    </div>
                    <h1 className="font-serif text-4xl font-bold">NyaayDheesAI</h1>
                    <p className="text-muted-foreground">Register for Judicial Case Analysis System</p>
                </div>

                {/* Signup Card */}
                <Card>
                    <CardHeader>
                        <CardTitle className="text-2xl">Create Account</CardTitle>
                        <CardDescription>Fill in your details to register</CardDescription>
                    </CardHeader>
                    <CardContent>
                        <form onSubmit={handleSubmit} className="space-y-4">
                            {error && (
                                <Alert variant="destructive">
                                    <AlertCircle className="h-4 w-4" />
                                    <AlertDescription>{error}</AlertDescription>
                                </Alert>
                            )}

                            {/* Role Selection */}
                            <div className="space-y-2">
                                <Label>Select Role</Label>
                                <Select value={role} onValueChange={(value: "judge" | "clerk") => setRole(value)}>
                                    <SelectTrigger>
                                        <SelectValue />
                                    </SelectTrigger>
                                    <SelectContent>
                                        <SelectItem value="judge">👨‍⚖️ Judge</SelectItem>
                                        <SelectItem value="clerk">👩‍💼 Clerk</SelectItem>
                                    </SelectContent>
                                </Select>
                            </div>

                            {/* Common Fields */}
                            <div className="grid grid-cols-2 gap-4">
                                <div className="space-y-2">
                                    <Label htmlFor="name">Full Name *</Label>
                                    <Input
                                        id="name"
                                        placeholder="Hon. R. Sharma"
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
                                        placeholder="judge@court.gov.in"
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

                            {/* Role-Specific Fields */}
                            {role === "judge" ? (
                                <div className="grid grid-cols-2 gap-4">
                                    <div className="space-y-2">
                                        <Label htmlFor="designation">Designation *</Label>
                                        <Input
                                            id="designation"
                                            placeholder="Additional Judge"
                                            value={formData.designation}
                                            onChange={(e) => setFormData({ ...formData, designation: e.target.value })}
                                            required
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <Label htmlFor="judge_code">Judge Code (Optional)</Label>
                                        <Input
                                            id="judge_code"
                                            placeholder="JDG-2024-001"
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

                            {/* Terms */}
                            <div className="flex items-center space-x-2">
                                <Checkbox
                                    id="terms"
                                    checked={termsAccepted}
                                    onCheckedChange={(checked) => setTermsAccepted(checked as boolean)}
                                />
                                <label htmlFor="terms" className="text-sm text-muted-foreground cursor-pointer">
                                    I accept the terms and conditions
                                </label>
                            </div>

                            <Button
                                type="submit"
                                className="w-full bg-primary text-primary-foreground hover:bg-primary/90"
                                disabled={loading}
                            >
                                {loading ? "Registering..." : "Register"}
                            </Button>

                            <div className="text-center text-sm text-muted-foreground">
                                Already have an account?{" "}
                                <Link to="/login" className="text-primary hover:underline font-medium">
                                    Login here
                                </Link>
                            </div>
                        </form>
                    </CardContent>
                </Card>
            </div>
        </div>
    );
};

export default Signup;
