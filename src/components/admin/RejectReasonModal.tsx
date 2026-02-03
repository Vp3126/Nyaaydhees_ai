import { useState } from "react";
import {
    Dialog,
    DialogContent,
    DialogDescription,
    DialogFooter,
    DialogHeader,
    DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { AlertCircle } from "lucide-react";

interface RejectReasonModalProps {
    isOpen: boolean;
    onClose: () => void;
    onSubmit: (reason: string) => void;
    userName: string;
    isLoading?: boolean;
}

export function RejectReasonModal({
    isOpen,
    onClose,
    onSubmit,
    userName,
    isLoading = false,
}: RejectReasonModalProps) {
    const [reason, setReason] = useState("");
    const [error, setError] = useState("");

    const handleSubmit = () => {
        if (!reason.trim()) {
            setError("Please provide a reason for rejection");
            return;
        }

        if (reason.trim().length < 10) {
            setError("Reason must be at least 10 characters long");
            return;
        }

        onSubmit(reason.trim());
        setReason("");
        setError("");
    };

    const handleClose = () => {
        setReason("");
        setError("");
        onClose();
    };

    return (
        <Dialog open={isOpen} onOpenChange={handleClose}>
            <DialogContent className="sm:max-w-[500px]">
                <DialogHeader>
                    <DialogTitle className="flex items-center gap-2">
                        <AlertCircle className="h-5 w-5 text-red-500" />
                        Reject User Registration
                    </DialogTitle>
                    <DialogDescription>
                        You are about to reject the registration for <strong>{userName}</strong>.
                        Please provide a clear reason that will be sent to the user via email.
                    </DialogDescription>
                </DialogHeader>

                <div className="space-y-4 py-4">
                    <div className="space-y-2">
                        <Label htmlFor="reason">Rejection Reason *</Label>
                        <Textarea
                            id="reason"
                            placeholder="e.g., Incomplete documentation, Invalid credentials, etc."
                            value={reason}
                            onChange={(e) => {
                                setReason(e.target.value);
                                setError("");
                            }}
                            rows={5}
                            maxLength={500}
                            className={error ? "border-red-500" : ""}
                            disabled={isLoading}
                        />
                        <div className="flex justify-between text-sm">
                            <span className="text-red-500">{error}</span>
                            <span className="text-muted-foreground">
                                {reason.length}/500 characters
                            </span>
                        </div>
                    </div>

                    <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3">
                        <p className="text-sm text-yellow-800">
                            <strong>Note:</strong> This reason will be sent to the user via email.
                            Please be professional and constructive.
                        </p>
                    </div>
                </div>

                <DialogFooter>
                    <Button
                        variant="outline"
                        onClick={handleClose}
                        disabled={isLoading}
                    >
                        Cancel
                    </Button>
                    <Button
                        variant="destructive"
                        onClick={handleSubmit}
                        disabled={isLoading}
                    >
                        {isLoading ? "Rejecting..." : "Reject User"}
                    </Button>
                </DialogFooter>
            </DialogContent>
        </Dialog>
    );
}
