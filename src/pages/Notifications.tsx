import { MainLayout } from "@/components/layout/MainLayout";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Bell, CheckCircle, AlertTriangle, FileText, FolderOpen, Clock, Trash2 } from "lucide-react";
import { Separator } from "@/components/ui/separator";

interface Notification {
    id: string;
    title: string;
    message: string;
    type: 'info' | 'success' | 'warning' | 'urgent';
    timestamp: string;
    read: boolean;
    icon: React.ElementType;
}

const Notifications = () => {
    // TODO: Fetch real notifications from API
    const notifications: Notification[] = [];

    const getTypeStyles = (type: string) => {
        switch (type) {
            case 'success':
                return 'border-l-4 border-l-success bg-success/5';
            case 'warning':
                return 'border-l-4 border-l-warning bg-warning/5';
            case 'urgent':
                return 'border-l-4 border-l-destructive bg-destructive/5';
            default:
                return 'border-l-4 border-l-primary bg-card';
        }
    };

    const getTypeBadge = (type: string) => {
        switch (type) {
            case 'success':
                return <Badge variant="default" className="bg-success text-success-foreground">Success</Badge>;
            case 'warning':
                return <Badge variant="default" className="bg-warning text-warning-foreground">Warning</Badge>;
            case 'urgent':
                return <Badge variant="destructive">Urgent</Badge>;
            default:
                return <Badge variant="secondary">Info</Badge>;
        }
    };

    const unreadCount = notifications.filter(n => !n.read).length;

    return (
        <MainLayout>
            <div className="space-y-6">
                <div className="flex items-center justify-between">
                    <div className="space-y-2">
                        <span className="text-primary font-medium tracking-widest uppercase text-sm">Updates</span>
                        <h1 className="font-serif text-4xl font-bold text-foreground">Notifications</h1>
                        <p className="text-muted-foreground text-lg">
                            {unreadCount} unread notification{unreadCount !== 1 ? 's' : ''}
                        </p>
                    </div>
                    <div className="flex gap-2">
                        <Button variant="outline">
                            <CheckCircle className="h-4 w-4 mr-2" />
                            Mark All Read
                        </Button>
                        <Button variant="outline">
                            <Trash2 className="h-4 w-4 mr-2" />
                            Clear All
                        </Button>
                    </div>
                </div>

                <div className="space-y-3">
                    {notifications.map((notification, index) => (
                        <Card
                            key={notification.id}
                            className={`${getTypeStyles(notification.type)} ${!notification.read ? 'shadow-md' : 'opacity-70'} transition-all hover:shadow-lg`}
                        >
                            <CardContent className="p-4">
                                <div className="flex items-start gap-4">
                                    <div className={`rounded-full p-2 ${notification.type === 'success' ? 'bg-success/20 text-success' :
                                        notification.type === 'warning' ? 'bg-warning/20 text-warning' :
                                            notification.type === 'urgent' ? 'bg-destructive/20 text-destructive' :
                                                'bg-primary/20 text-primary'
                                        }`}>
                                        <notification.icon className="h-5 w-5" />
                                    </div>

                                    <div className="flex-1 space-y-1">
                                        <div className="flex items-center justify-between">
                                            <h3 className="font-semibold text-foreground">{notification.title}</h3>
                                            {getTypeBadge(notification.type)}
                                        </div>
                                        <p className="text-sm text-muted-foreground">{notification.message}</p>
                                        <div className="flex items-center gap-4 mt-2">
                                            <span className="text-xs text-muted-foreground">{notification.timestamp}</span>
                                            {!notification.read && (
                                                <Badge variant="outline" className="text-xs">New</Badge>
                                            )}
                                        </div>
                                    </div>

                                    <Button variant="ghost" size="sm">
                                        <Trash2 className="h-4 w-4" />
                                    </Button>
                                </div>
                            </CardContent>
                        </Card>
                    ))}
                </div>

                {notifications.length === 0 && (
                    <Card className="p-12">
                        <div className="text-center space-y-4">
                            <div className="flex justify-center">
                                <div className="rounded-full bg-muted p-4">
                                    <Bell className="h-8 w-8 text-muted-foreground" />
                                </div>
                            </div>
                            <div className="space-y-2">
                                <h3 className="font-semibold text-lg">No notifications</h3>
                                <p className="text-muted-foreground">You're all caught up!</p>
                            </div>
                        </div>
                    </Card>
                )}
            </div>
        </MainLayout>
    );
};

export default Notifications;
