using System.Security.Claims;
using EventsAPI.DTOs.Events;
using EventsAPI.Services;
using EventsAPI.Services.Interfaces;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace EventsAPI.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    [Authorize]
    public class ManagersController : ControllerBase
    {
        private readonly IEventService _eventService;

        public ManagersController(IEventService eventService)
        {
            _eventService = eventService;
        }

        [HttpPost("events")]
        public async Task<IActionResult> CreateEvent([FromBody] CreateEventDto createEventDto)
        {
            try
            {
                var managerEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(managerEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                var eventDto = await _eventService.CreateEventAsync(createEventDto, managerEmail);
                return Ok(eventDto);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpGet("events")]
        public async Task<IActionResult> GetCompanyEvents()
        {
            try
            {
                var managerEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(managerEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                var events = await _eventService.GetCompanyEventsAsync(managerEmail);
                return Ok(events);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpGet("events/{eventId}")]
        public async Task<IActionResult> GetEvent(Guid eventId)
        {
            try
            {
                var userEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(userEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                var eventDto = await _eventService.GetEventAsync(eventId, userEmail);
                return Ok(eventDto);
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpPut("events/{eventId}")]
        public async Task<IActionResult> UpdateEvent(Guid eventId, [FromBody] UpdateEventDto updateEventDto)
        {
            try
            {
                var managerEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(managerEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                await _eventService.UpdateEventAsync(eventId, updateEventDto, managerEmail);
                return Ok(new { message = "Событие обновлено" });
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }

        [HttpDelete("events/{eventId}")]
        public async Task<IActionResult> DeleteEvent(Guid eventId)
        {
            try
            {
                var managerEmail = JwtService.GetEmailFromClaims(HttpContext);
                if (string.IsNullOrEmpty(managerEmail))
                {
                    return Unauthorized(new { message = "Email not found in token" });
                }

                await _eventService.DeleteEventAsync(eventId, managerEmail);
                return Ok(new { message = "Событие удалено" });
            }
            catch (Exception ex)
            {
                return BadRequest(new { message = ex.Message });
            }
        }
    }
}