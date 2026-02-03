import { MainLayout } from "@/components/layout/MainLayout";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Switch } from "@/components/ui/switch";
import { Separator } from "@/components/ui/separator";
import { User, Bell, Shield, Database, Moon, Sun } from "lucide-react";
import { useState } from "react";

const Settings = () => {
    const [darkMode, setDarkMode] = useState(false);
    const [notifications, setNotifications] = useState(true);
    const [autoSave, setAutoSave] = useState(true);

    return (
        <MainLayout>
            <div className="space-y-6">
                <div className="space-y-2">
                    <span className="text-primary font-medium tracking-widest uppercase text-sm">Configuration</span>
                    <h1 className="font-serif text-4xl font-bold text-foreground">Settings</h1>
                    <p className="text-muted-foreground text-lg">
                        Manage your account and application preferences
                    </p>
                </div>

                <div className="grid gap-6">
                    {/* Profile Settings */}
                    <Card>
                        <CardHeader>
                            <div className="flex items-center gap-2">
                                <User className="h-5 w-5 text-primary" />
                                <CardTitle>Profile Settings</CardTitle>
                            </div>
                            <CardDescription>Update your personal information</CardDescription>
                        </CardHeader>
                        <CardContent className="space-y-4">
                            <div className="grid grid-cols-2 gap-4">
                                <div className="space-y-2">
                                    <Label htmlFor="name">Full Name</Label>
                                    <Input id="name" defaultValue="Hon. R. Sharma" />
                                </div>
                                <div className="space-y-2">
                                    <Label htmlFor="designation">Designation</Label>
                                    <Input id="designation" defaultValue="High Court Judge" />
                                </div>
                            </div>
                            <div className="space-y-2">
                                <Label htmlFor="email">Email Address</Label>
                                <Input id="email" type="email" defaultValue="r.sharma@judiciary.gov.in" />
                            </div>
                            <div className="space-y-2">
                                <Label htmlFor="court">Court Assignment</Label>
                                <Input id="court" defaultValue="Delhi High Court" />
                            </div>
                            <Button className="bg-primary text-primary-foreground hover:bg-primary/90">
                                Save Changes
                            </Button>
                        </CardContent>
                    </Card>

                    {/* Notification Settings */}
                    <Card>
                        <CardHeader>
                            <div className="flex items-center gap-2">
                                <Bell className="h-5 w-5 text-primary" />
                                <CardTitle>Notification Preferences</CardTitle>
                            </div>
                            <CardDescription>Configure how you receive updates</CardDescription>
                        </CardHeader>
                        <CardContent className="space-y-4">
                            <div className="flex items-center justify-between">
                                <div className="space-y-0.5">
                                    <Label>Email Notifications</Label>
                                    <p className="text-sm text-muted-foreground">Receive updates via email</p>
                                </div>
                                <Switch checked={notifications} onCheckedChange={setNotifications} />
                            </div>
                            <Separator />
                            <div className="flex items-center justify-between">
                                <div className="space-y-0.5">
                                    <Label>Case Updates</Label>
                                    <p className="text-sm text-muted-foreground">Notify when case status changes</p>
                                </div>
                                <Switch defaultChecked />
                            </div>
                            <Separator />
                            <div className="flex items-center justify-between">
                                <div className="space-y-0.5">
                                    <Label>Document Processing</Label>
                                    <p className="text-sm text-muted-foreground">Alert when documents are analyzed</p>
                                </div>
                                <Switch defaultChecked />
                            </div>
                        </CardContent>
                    </Card>

                    {/* System Settings */}
                    <Card>
                        <CardHeader>
                            <div className="flex items-center gap-2">
                                <Shield className="h-5 w-5 text-primary" />
                                <CardTitle>System Preferences</CardTitle>
                            </div>
                            <CardDescription>Customize application behavior</CardDescription>
                        </CardHeader>
                        <CardContent className="space-y-4">
                            <div className="flex items-center justify-between">
                                <div className="space-y-0.5 flex items-center gap-2">
                                    {darkMode ? <Moon className="h-4 w-4" /> : <Sun className="h-4 w-4" />}
                                    <div>
                                        <Label>Dark Mode</Label>
                                        <p className="text-sm text-muted-foreground">Toggle dark theme</p>
                                    </div>
                                </div>
                                <Switch checked={darkMode} onCheckedChange={setDarkMode} />
                            </div>
                            <Separator />
                            <div className="flex items-center justify-between">
                                <div className="space-y-0.5">
                                    <Label>Auto-Save</Label>
                                    <p className="text-sm text-muted-foreground">Automatically save changes</p>
                                </div>
                                <Switch checked={autoSave} onCheckedChange={setAutoSave} />
                            </div>
                            <Separator />
                            <div className="flex items-center justify-between">
                                <div className="space-y-0.5">
                                    <Label>Compact View</Label>
                                    <p className="text-sm text-muted-foreground">Show more content per page</p>
                                </div>
                                <Switch />
                            </div>
                        </CardContent>
                    </Card>

                    {/* Data Management */}
                    <Card>
                        <CardHeader>
                            <div className="flex items-center gap-2">
                                <Database className="h-5 w-5 text-primary" />
                                <CardTitle>Data Management</CardTitle>
                            </div>
                            <CardDescription>Manage your data and privacy</CardDescription>
                        </CardHeader>
                        <CardContent className="space-y-4">
                            <div className="space-y-2">
                                <Label>Export Data</Label>
                                <p className="text-sm text-muted-foreground mb-2">
                                    Download all your case data and documents
                                </p>
                                <Button variant="outline">Export All Data</Button>
                            </div>
                            <Separator />
                            <div className="space-y-2">
                                <Label className="text-destructive">Danger Zone</Label>
                                <p className="text-sm text-muted-foreground mb-2">
                                    Permanently delete your account and all associated data
                                </p>
                                <Button variant="destructive">Delete Account</Button>
                            </div>
                        </CardContent>
                    </Card>
                </div>
            </div>
        </MainLayout>
    );
};

export default Settings;
