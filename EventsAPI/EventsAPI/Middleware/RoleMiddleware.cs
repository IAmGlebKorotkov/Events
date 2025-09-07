using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;
using System.Security.Claims;

namespace EventsAPI.Middleware
{
    public static class RoleMiddleware
    {
        public static bool IsDeanery(HttpContext context)
        {
            var role = context.User.FindFirst(ClaimTypes.Role)?.Value;
            return role == "Deanery";
        }

        public static bool IsManager(HttpContext context)
        {
            var role = context.User.FindFirst(ClaimTypes.Role)?.Value;
            return role == "Manager" || role == "Deanery";
        }

        public static bool IsStudent(HttpContext context)
        {
            var role = context.User.FindFirst(ClaimTypes.Role)?.Value;
            return role == "Student" || role == "Manager" || role == "Deanery";
        }

        public static bool IsApproved(HttpContext context)
        {
            var isApproved = context.User.FindFirst("IsApproved")?.Value;
            return bool.TryParse(isApproved, out var approved) && approved;
        }
    }
}